"""
Scraper pour Wiijob.com
"""
from app.scrapers.base_scraper import BaseScraper
from urllib.parse import urljoin
from flask import current_app
import re


class WiijobScraper(BaseScraper):
    """Scraper pour Wiijob.com - offres d'emploi au Bénin"""
    
    def __init__(self):
        super().__init__("Wiijob", "https://wiijob.com/offres-emploi-localisation/benin/")
    
    def scrape(self):
        """Scrape les offres de Wiijob"""
        jobs_data = []
        soup = self.fetch_page(self.base_url)
        
        if not soup:
            print(f"❌ {self.name}: Impossible de récupérer la page")
            return jobs_data
        
        max_jobs = current_app.config.get('MAX_JOBS_PER_SITE', 20)
        
        # Wiijob utilise probablement un système de job listings
        # Cherchons les articles ou divs de jobs
        job_listings = soup.find_all('article', class_=re.compile('job|listing|post'))
        
        if not job_listings:
            # Essayer d'autres sélecteurs possibles
            job_listings = soup.find_all('div', class_=re.compile('job-item|job-card|job_listing'))
        
        if not job_listings:
            # Essayer les liens directs vers les offres
            job_listings = soup.find_all('a', href=re.compile(r'/offre[s]?[-_]?emploi/|/job/'))
        
        print(f"🔍 {self.name}: {len(job_listings)} éléments trouvés")
        
        for item in job_listings[:max_jobs]:
            try:
                # Extraire le titre
                titre_tag = item.find(['h2', 'h3', 'h4', 'a'], class_=re.compile('title|job-title|entry-title'))
                if not titre_tag and item.name == 'a':
                    titre_tag = item
                
                if not titre_tag:
                    continue
                
                titre = titre_tag.get_text(strip=True)
                
                # Extraire le lien
                if item.name == 'a':
                    lien = item.get('href', '')
                else:
                    lien_tag = item.find('a', href=True)
                    lien = lien_tag['href'] if lien_tag else ''
                
                if not lien:
                    continue
                
                lien = urljoin(self.base_url, lien)
                
                # Extraire l'entreprise
                entreprise_tag = item.find(['span', 'div', 'p'], class_=re.compile('company|entreprise|employer'))
                entreprise = entreprise_tag.get_text(strip=True) if entreprise_tag else "Non spécifié"
                
                # Extraire la localisation
                loc_tag = item.find(['span', 'div', 'p'], class_=re.compile('location|lieu|localisation|ville'))
                localisation = loc_tag.get_text(strip=True) if loc_tag else "Bénin"
                
                # Nettoyer la localisation
                if not localisation or localisation.lower() in ['', 'non spécifié']:
                    localisation = "Bénin"
                
                jobs_data.append({
                    'titre': titre,
                    'entreprise': entreprise,
                    'localisation': localisation,
                    'site_source': self.name,
                    'lien': lien
                })
                
            except Exception as e:
                print(f"⚠️  Erreur parsing {self.name}: {str(e)}")
                continue
        
        print(f"✅ {self.name}: {len(jobs_data)} offres extraites")
        return jobs_data