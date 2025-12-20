"""
Scraper pour offresdemplois.bj
Version optimisée basée sur la structure HTML réelle
"""
from app.scrapers.base_scraper import BaseScraper
from urllib.parse import urljoin
from flask import current_app
import re
from datetime import datetime


class OffresdemploisBJScraper(BaseScraper):
    """Scraper pour offresdemplois.bj"""
    
    def __init__(self):
        super().__init__("OffresdemploisBJ", "https://offresdemplois.bj")
        self.main_url = "https://offresdemplois.bj/"
    
    def scrape(self):
        """Scrape les offres de offresdemplois.bj"""
        jobs_data = []
        
        print(f"🔍 {self.name}: Lancement du scraping...")
        
        soup = self.fetch_page(self.main_url)
        
        if not soup:
            print(f"❌ {self.name}: Impossible de récupérer la page")
            return jobs_data
        
        max_jobs = current_app.config.get('MAX_JOBS_PER_SITE', 100)
        
        # Chercher tous les liens "Détail" qui pointent vers liste_details/
        detail_links = soup.find_all('a', href=re.compile(r'liste_details/'))
        
        print(f"🔍 {len(detail_links)} liens de détails détectés")
        
        # Pour chaque lien, remonter au conteneur parent et extraire les infos
        seen_ids = set()
        
        for detail_link in detail_links:
            try:
                # Extraire l'ID unique
                href = detail_link.get('href', '')
                job_id_match = re.search(r'liste_details/([a-f0-9]+)', href)
                if job_id_match:
                    job_id = job_id_match.group(1)
                    if job_id in seen_ids:
                        continue
                    seen_ids.add(job_id)
                
                # Remonter au parent contenant toutes les infos
                # La structure typique est un conteneur avec h6 (titre) + textes + lien
                parent = detail_link.find_parent()
                
                # Chercher le h6 dans ce parent ou dans les siblings précédents
                titre = None
                search_elem = detail_link
                
                # Remonter jusqu'à trouver un h6
                for _ in range(5):  # Limiter la recherche à 5 niveaux
                    if search_elem:
                        h6 = search_elem.find_previous('h6')
                        if h6:
                            titre_text = h6.get_text(strip=True)
                            # Vérifier que c'est bien un titre d'offre (pas un titre de section)
                            if titre_text and len(titre_text) > 3:
                                if titre_text.lower() not in ['postes disponibles', 'choisissez ce dont vous avez besoin']:
                                    titre = titre_text
                                    break
                        search_elem = search_elem.parent
                
                if not titre:
                    continue
                
                # Construire l'URL complète
                lien = urljoin(self.base_url, href)
                
                # Trouver le conteneur qui a toutes les infos
                # Chercher dans les parents jusqu'à trouver celui qui contient les dates
                info_container = detail_link.find_parent()
                container_text = ""
                
                for _ in range(5):
                    if info_container:
                        container_text = info_container.get_text()
                        if 'Publier le:' in container_text and 'Date dépôt' in container_text:
                            break
                        info_container = info_container.parent
                
                # Extraire les dates
                date_publication = None
                date_cloture = None
                
                if container_text:
                    # Pattern: "Publier le: DD/MM/YYYY"
                    pub_match = re.search(r'Publier le:\s*(\d{2}/\d{2}/\d{4})', container_text)
                    if pub_match:
                        try:
                            date_publication = self._parse_date(pub_match.group(1))
                        except:
                            pass
                    
                    # Pattern: "Date dépôt de dossier DD/MM/YYYY"
                    depot_match = re.search(r'Date dépôt de dossier\s*(\d{2}/\d{2}/\d{4})', container_text)
                    if depot_match:
                        try:
                            date_cloture = self._parse_date(depot_match.group(1))
                        except:
                            pass
                
                # Localisation
                localisation = "Bénin"
                if container_text:
                    if 'Pays de travail:' in container_text:
                        pays_match = re.search(r'Pays de travail:\s*([^\n]+)', container_text)
                        if pays_match:
                            pays = pays_match.group(1).strip()
                            if pays and pays.lower() not in ['', 'benin', 'bénin']:
                                localisation = pays
                
                # Construire le dictionnaire
                job_dict = {
                    'titre': titre,
                    'entreprise': "Non spécifié",
                    'localisation': localisation,
                    'site_source': self.name,
                    'lien': lien
                }
                
                if date_publication:
                    job_dict['date_publication'] = date_publication
                
                if date_cloture:
                    job_dict['date_cloture'] = date_cloture
                
                jobs_data.append(job_dict)
                
                if len(jobs_data) >= max_jobs:
                    break
                    
            except Exception as e:
                print(f"⚠️  Erreur parsing offre: {str(e)}")
                continue
        
        print(f"✅ {self.name}: {len(jobs_data)} offres extraites")
        return jobs_data
    
    def _parse_date(self, date_str):
        """
        Parse une date au format DD/MM/YYYY
        Ex: "17/12/2025" -> date object
        """
        try:
            return datetime.strptime(date_str, '%d/%m/%Y').date()
        except:
            return None