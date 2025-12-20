"""
Scraper pour JobBenin.com
Version optimisée basée sur la structure réelle du site
"""
from app.scrapers.base_scraper import BaseScraper
from urllib.parse import urljoin
from flask import current_app
import requests
from bs4 import BeautifulSoup
import re
from datetime import datetime


class JobBeninScraper(BaseScraper):
    """Scraper optimisé pour JobBenin.com"""
    
    def __init__(self):
        super().__init__("JobBenin", "https://jobbenin.com")
        # URL de recherche réelle
        self.search_url = "https://jobbenin.com/recherche-emploi/resultat-de-recherche/"
    
    def scrape(self):
        """Scrape les offres via recherche POST"""
        jobs_data = []
        max_jobs = current_app.config.get('MAX_JOBS_PER_SITE', 200)
        
        print(f"🔍 {self.name}: Lancement du scraping...")
        
        # Effectuer une recherche large (vide = toutes les offres)
        jobs = self._scrape_via_search("")
        
        if jobs:
            jobs_data.extend(jobs[:max_jobs])
            print(f"✅ {self.name}: {len(jobs_data)} offres extraites")
        else:
            print(f"⚠️  {self.name}: Aucune offre trouvée")
        
        return jobs_data
    
    def _scrape_via_search(self, keyword=""):
        """
        Effectue une recherche POST et extrait les offres
        
        Args:
            keyword: Mot-clé de recherche (vide = toutes offres)
        """
        jobs = []
        
        try:
            # Préparer la requête POST
            headers = {
                'User-Agent': current_app.config['USER_AGENT'],
                'Content-Type': 'application/x-www-form-urlencoded',
                'Referer': 'https://jobbenin.com/recherche-emploi/',
                'Origin': 'https://jobbenin.com',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Language': 'fr-FR,fr;q=0.9,en;q=0.8',
            }
            
            # Données du formulaire
            data = {
                'recherche': keyword,
                'recherche_btn': ''  # Bouton de soumission
            }
            
            timeout = current_app.config['REQUEST_TIMEOUT']
            
            # Faire la requête POST
            print(f"📡 POST vers {self.search_url} avec keyword='{keyword}'")
            response = requests.post(
                self.search_url,
                data=data,
                headers=headers,
                timeout=timeout,
                allow_redirects=True
            )
            
            response.raise_for_status()
            
            # Parser le HTML
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extraire les offres
            jobs = self._extract_jobs_from_soup(soup)
            
        except Exception as e:
            print(f"❌ Erreur lors de la recherche: {str(e)}")
        
        return jobs
    
    def _extract_jobs_from_soup(self, soup):
        """Extrait les offres depuis le HTML de résultat"""
        jobs = []
        
        if not soup:
            return jobs
        
        # Structure exacte de JobBenin:
        # <div class="col-lg-4 col-md-6 card-card">
        #   <div class="job-bx style-1">
        job_cards = soup.find_all('div', class_='card-card')
        
        if not job_cards:
            print(f"⚠️  Aucune card-card trouvée, essai avec job-bx")
            job_cards = soup.find_all('div', class_='job-bx')
        
        print(f"🔍 {len(job_cards)} offres détectées dans le HTML")
        
        for card in job_cards:
            try:
                job_dict = self._parse_job_card(card)
                if job_dict:
                    jobs.append(job_dict)
            except Exception as e:
                print(f"⚠️  Erreur parsing carte: {str(e)}")
                continue
        
        return jobs
    
    def _parse_job_card(self, card):
        """
        Parse une carte d'offre JobBenin
        
        Structure HTML:
        <div class="job-bx style-1">
            <div class="job-contant">
                <h4><a href="../../details-offres?offre_emploi=XXX">Titre</a></h4>
                <p class="text"><i class="fa fa-map-marker-alt"></i>Localisation</p>
                <p class="text"><i class="fa fa-city"></i>Ville ... <i class="fa fa-user-graduate"></i>Diplôme</p>
            </div>
        </div>
        """
        # Chercher le conteneur job-contant
        job_content = card.find('div', class_='job-contant')
        
        if not job_content:
            return None
        
        # 1. TITRE - dans <h4><a>
        titre_tag = job_content.find('h4')
        if not titre_tag:
            return None
        
        titre_link = titre_tag.find('a')
        if not titre_link:
            return None
        
        titre = titre_link.get_text(strip=True)
        lien = titre_link.get('href', '')
        
        if not titre or not lien:
            return None
        
        # Construire l'URL complète
        lien = urljoin(self.base_url, lien)
        
        # 2. LOCALISATION - Premier <p> avec icône map-marker-alt
        localisation = "Bénin"
        loc_paragraphs = job_content.find_all('p', class_='text')
        
        for p in loc_paragraphs:
            icon = p.find('i', class_=re.compile('map-marker'))
            if icon:
                # Le texte après l'icône est la localisation
                loc_text = p.get_text(strip=True)
                # Retirer l'icône du texte
                localisation = re.sub(r'^\s*', '', loc_text).strip()
                break
        
        # 3. VILLE et DIPLÔME - Deuxième <p> avec icônes city et user-graduate
        ville = None
        for p in loc_paragraphs:
            city_icon = p.find('i', class_=re.compile('city'))
            if city_icon:
                # Extraire le texte, format: "Cotonou  Diplôme"
                text = p.get_text(strip=True)
                # Séparer ville et diplôme
                parts = text.split('\xa0')  # Non-breaking space
                if parts:
                    ville = parts[0].strip()
                break
        
        # Si on a trouvé une ville spécifique, l'utiliser comme localisation
        if ville and ville not in ['', 'Non-défini']:
            localisation = ville
        
        # 4. ENTREPRISE - pas dans le HTML fourni, donc "Non spécifié"
        # Mais on peut essayer de le trouver dans le span "media"
        entreprise = "Non spécifié"
        media_span = card.find('span', class_='media')
        if media_span:
            media_text = media_span.get_text(strip=True)
            # C'est plutôt la région (ex: "Littoral")
            # On garde "Non spécifié" pour l'entreprise
        
        # 5. DATE DE PUBLICATION - dans le premier <li>
        date_publication = None
        date_li = card.find('li')
        if date_li:
            date_link = date_li.find('a', class_='job-day')
            if date_link:
                date_text = date_link.get_text(strip=True)
                # Format: "20 Mars 2025"
                try:
                    date_publication = self._parse_french_date(date_text)
                except:
                    pass
        
        # Nettoyer la localisation
        if localisation:
            # Retirer les icônes Unicode restantes
            localisation = re.sub(r'[\u200b-\u200f\u202a-\u202e]', '', localisation)
            localisation = localisation.strip()
        
        if not localisation or localisation.lower() in ['', 'non-défini', 'non spécifié']:
            localisation = "Bénin"
        
        job_dict = {
            'titre': titre,
            'entreprise': entreprise,
            'localisation': localisation,
            'site_source': self.name,
            'lien': lien
        }
        
        if date_publication:
            job_dict['date_publication'] = date_publication
        
        return job_dict
    
    def _parse_french_date(self, date_str):
        """
        Parse une date en français
        Ex: "20 Mars 2025" -> date object
        """
        # Mapping des mois français
        mois_fr = {
            'janvier': 1, 'jan': 1,
            'février': 2, 'fév': 2, 'fevrier': 2,
            'mars': 3, 'mar': 3,
            'avril': 4, 'avr': 4,
            'mai': 5,
            'juin': 6,
            'juillet': 7, 'juil': 7,
            'août': 8, 'aout': 8,
            'septembre': 9, 'sept': 9, 'sep': 9,
            'octobre': 10, 'oct': 10,
            'novembre': 11, 'nov': 11,
            'décembre': 12, 'déc': 12, 'dec': 12
        }
        
        # Nettoyer la chaîne
        date_str = date_str.strip().lower()
        
        # Pattern: "20 mars 2025"
        match = re.search(r'(\d{1,2})\s+([a-zéû]+)\s+(\d{4})', date_str)
        
        if match:
            jour = int(match.group(1))
            mois_nom = match.group(2)
            annee = int(match.group(3))
            
            mois = mois_fr.get(mois_nom)
            
            if mois:
                return datetime(annee, mois, jour).date()
        
        return None