"""
Scraper pour BJemploi.com
Version optimisée basée sur la structure réelle du site
"""
from app.scrapers.base_scraper import BaseScraper
from urllib.parse import urljoin
from flask import current_app
import re
from datetime import datetime


class BJEmploiScraper(BaseScraper):
    """Scraper pour BJemploi.com - 1er site d'emploi au Bénin"""
    
    def __init__(self):
        super().__init__("BJemploi", "https://www.bjemploi.com")
        # URL pour récupérer TOUTES les offres
        self.search_url = "https://www.bjemploi.com/recherche.php?action=resultat_offre&q=tout&secteur=tout&type_contrat=tout"
    
    def scrape(self):
        """Scrape les offres de BJemploi"""
        jobs_data = []
        
        print(f"🔍 {self.name}: Lancement du scraping...")
        
        # Récupérer la page de recherche
        soup = self.fetch_page(self.search_url)
        
        if not soup:
            print(f"❌ {self.name}: Impossible de récupérer la page")
            return jobs_data
        
        max_jobs = current_app.config.get('MAX_JOBS_PER_SITE', 100)
        
        # Structure BJemploi: <div class="div_rz_ance_gnral div_rz_ance">
        job_divs = soup.find_all('div', class_='div_rz_ance_gnral')
        
        print(f"🔍 {len(job_divs)} offres détectées dans le HTML")
        
        seen_ids = set()  # Pour éviter les doublons
        
        for job_div in job_divs:
            try:
                job_dict = self._parse_job_div(job_div)
                
                if job_dict:
                    # Vérifier les doublons via l'ID
                    annonce_id = re.search(r'annonce-details-(\d+)\.html', job_dict['lien'])
                    if annonce_id:
                        aid = annonce_id.group(1)
                        if aid in seen_ids:
                            continue
                        seen_ids.add(aid)
                    
                    jobs_data.append(job_dict)
                    
                    if len(jobs_data) >= max_jobs:
                        break
                        
            except Exception as e:
                print(f"⚠️  Erreur parsing carte: {str(e)}")
                continue
        
        print(f"✅ {self.name}: {len(jobs_data)} offres extraites sur {len(job_divs)} disponibles")
        return jobs_data
    
    def _parse_job_div(self, job_div):
        """
        Parse une div d'offre BJemploi
        
        Structure HTML:
        <div class="div_rz_ance_gnral div_rz_ance">
            <table>
                <tr><td class="td_rz_ance">
                    <a href="annonce-details-2311.html">
                        <span class="txt_fs11_c">Titre</span>
                    </a>
                </td></tr>
            </table>
            <table class="tab_rz_ance">
                <tr>
                    <td><!-- Logo --></td>
                    <td>
                        <!-- Entreprise -->
                        <i class="fa fa-institution"></i>
                        <a href="recherche_offre-structure-...">Entreprise</a>
                        
                        <!-- Localisation -->
                        <i class="fa fa-map-marker"></i>
                        <a href="recherche_offre-lieu-...">Lieu</a>
                        
                        <!-- Autres infos... -->
                    </td>
                </tr>
            </table>
        </div>
        """
        
        # 1. TITRE - Dans le premier <table> avec class="td_rz_ance"
        titre_cell = job_div.find('td', class_='td_rz_ance')
        if not titre_cell:
            return None
        
        titre_link = titre_cell.find('a')
        if not titre_link:
            return None
        
        # Le titre est dans le <span class="txt_fs11_c">
        titre_span = titre_link.find('span', class_='txt_fs11_c')
        if not titre_span:
            return None
        
        titre = titre_span.get_text(strip=True)
        lien = titre_link.get('href', '')
        
        if not titre or not lien:
            return None
        
        # Construire l'URL complète
        lien = urljoin(self.base_url, lien)
        
        # 2. ENTREPRISE - Chercher le lien avec "recherche_offre-structure-"
        entreprise = "Non spécifié"
        struct_link = job_div.find('a', href=re.compile(r'recherche_offre-structure-'))
        if struct_link:
            entreprise_span = struct_link.find('span')
            if entreprise_span:
                entreprise = entreprise_span.get_text(strip=True)
            else:
                entreprise = struct_link.get_text(strip=True)
        
        # 3. LOCALISATION - Chercher le lien avec "recherche_offre-lieu-"
        localisation = "Bénin"
        lieu_link = job_div.find('a', href=re.compile(r'recherche_offre-lieu-'))
        if lieu_link:
            localisation = lieu_link.get_text(strip=True)
        
        # 4. SECTEUR - Chercher le lien avec "recherche_offre-secteur-"
        secteur = None
        secteur_link = job_div.find('a', href=re.compile(r'recherche_offre-secteur-'))
        if secteur_link:
            secteur = secteur_link.get_text(strip=True)
        
        # 5. TYPE DE CONTRAT - Chercher le lien avec "recherche_offre-categorie-"
        type_contrat = None
        contrat_link = job_div.find('a', href=re.compile(r'recherche_offre-categorie-'))
        if contrat_link:
            type_contrat = contrat_link.get_text(strip=True)
        
        # 6. DIPLÔME - Chercher le lien avec "recherche_offre-diplome-"
        diplome = None
        diplome_link = job_div.find('a', href=re.compile(r'recherche_offre-diplome-'))
        if diplome_link:
            diplome_text = diplome_link.get_text(strip=True)
            if diplome_text:  # Seulement si non vide
                diplome = diplome_text
        
        # 7. DATES - Chercher dans le texte
        date_publication = None
        date_cloture = None
        
        # Trouver le <td> qui contient les infos
        info_td = job_div.find('td', style=re.compile(r'width:80%'))
        if info_td:
            text = info_td.get_text()
            
            # Date de publication: "Publiée le" suivi de la date
            pub_match = re.search(r'Publiée le[:\s]*(\d{2}/\d{2}/\d{2})', text)
            if pub_match:
                try:
                    date_publication = self._parse_date(pub_match.group(1))
                except:
                    pass
            
            # Date de clôture: chercher le pattern DD-MM-YYYY
            cloture_match = re.search(r'(\d{2}-\d{2}-\d{4})', text)
            if cloture_match:
                try:
                    date_cloture = self._parse_date_cloture(cloture_match.group(1))
                except:
                    pass
        
        # Nettoyer la localisation
        if localisation:
            localisation = localisation.strip()
            # Décoder les entités HTML si nécessaire
            localisation = localisation.replace('&#039;', "'")
            localisation = localisation.replace('&eacute;', 'é')
        
        if not localisation or localisation.lower() in ['', 'non-défini', 'non spécifié']:
            localisation = "Bénin"
        
        # Construire le dictionnaire
        job_dict = {
            'titre': titre,
            'entreprise': entreprise,
            'localisation': localisation,
            'site_source': self.name,
            'lien': lien
        }
        
        # Ajouter les champs optionnels s'ils existent
        if secteur:
            job_dict['secteur'] = secteur
        
        if type_contrat:
            job_dict['type_contrat'] = type_contrat
        
        if diplome:
            job_dict['diplome'] = diplome
        
        if date_publication:
            job_dict['date_publication'] = date_publication
        
        if date_cloture:
            job_dict['date_cloture'] = date_cloture
        
        return job_dict
    
    def _parse_date(self, date_str):
        """
        Parse une date au format DD/MM/YY
        Ex: "10/12/25" -> date object
        """
        try:
            # Format: DD/MM/YY
            return datetime.strptime(date_str, '%d/%m/%y').date()
        except:
            return None
    
    def _parse_date_cloture(self, date_str):
        """
        Parse une date de clôture au format DD-MM-YYYY
        Ex: "08-01-2026" -> date object
        """
        try:
            # Format: DD-MM-YYYY
            return datetime.strptime(date_str, '%d-%m-%Y').date()
        except:
            return None