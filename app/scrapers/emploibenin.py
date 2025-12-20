"""
Scraper pour EmploiBenin.com
"""
from app.scrapers.base_scraper import BaseScraper
from urllib.parse import urljoin
from flask import current_app
import re


class EmploiBeninScraper(BaseScraper):
    """Scraper pour EmploiBenin.com"""
    
    def __init__(self):
        super().__init__("EmploiBenin", "https://www.emploibenin.com")
    
    def scrape(self):
        """Scrape les offres d'EmploiBenin"""
        jobs_data = []
        soup = self.fetch_page(self.base_url)
        
        if not soup:
            return jobs_data
        
        max_jobs = current_app.config.get('MAX_JOBS_PER_SITE', 20)
        
        # Adapter ces sélecteurs selon la structure réelle du site
        job_cards = soup.find_all('div', class_=['job-item', 'job-card', 'job-listing'])
        
        for card in job_cards[:max_jobs]:
            try:
                titre = card.find(['h2', 'h3', 'a'], class_=re.compile('title|job-title'))
                entreprise = card.find(['span', 'div'], class_=re.compile('company|entreprise'))
                localisation = card.find(['span', 'div'], class_=re.compile('location|localisation'))
                lien_tag = card.find('a', href=True)
                
                if titre and lien_tag:
                    jobs_data.append({
                        'titre': titre.get_text(strip=True),
                        'entreprise': entreprise.get_text(strip=True) if entreprise else "Non spécifié",
                        'localisation': localisation.get_text(strip=True) if localisation else "Bénin",
                        'site_source': self.name,
                        'lien': urljoin(self.base_url, lien_tag['href'])
                    })
            except Exception as e:
                print(f"⚠️  Erreur parsing EmploiBenin: {str(e)}")
                continue
        
        print(f"✅ EmploiBenin: {len(jobs_data)} offres trouvées")
        return jobs_data