"""
Service pour gérer le scraping et la sauvegarde en base de données
"""
import time
from typing import List, Dict, Tuple
from app.extensions import db
from app.models.job_offer import JobOffer
from app.scrapers import (
    EmploiBeninScraper,
    WiijobScraper,
    BJEmploiScraper,
    JobBeninScraper, 
    OffresdemploisBJScraper
)


class ScraperService:
    """Service de scraping avec sauvegarde en base de données"""
    
    def __init__(self):
        self.scrapers = [
            EmploiBeninScraper(),
            WiijobScraper(),
            BJEmploiScraper(),
            JobBeninScraper(), 
            OffresdemploisBJScraper()
        ]
    
    def scrape_and_save_all(self) -> Dict:
        """
        Scrape tous les sites et sauvegarde en base de données
        Retourne un rapport détaillé
        """
        report = {
            'total_scraped': 0,
            'new_jobs': 0,
            'updated_jobs': 0,
            'errors': 0,
            'by_site': {},
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
        }
        
        for scraper in self.scrapers:
            site_report = self._scrape_site(scraper)
            report['total_scraped'] += site_report['scraped']
            report['new_jobs'] += site_report['new']
            report['updated_jobs'] += site_report['updated']
            report['errors'] += site_report['errors']
            report['by_site'][scraper.name] = site_report
            
            # Pause entre les sites
            time.sleep(1)
        
        # Commit final
        try:
            db.session.commit()
            print(f"✅ Scraping terminé: {report['new_jobs']} nouvelles, {report['updated_jobs']} mises à jour")
        except Exception as e:
            db.session.rollback()
            print(f"❌ Erreur lors du commit: {str(e)}")
            report['errors'] += 1
        
        return report
    
    def _scrape_site(self, scraper) -> Dict:
        """Scrape un site spécifique"""
        site_report = {
            'scraped': 0,
            'new': 0,
            'updated': 0,
            'errors': 0
        }
        
        try:
            print(f"🔍 Scraping {scraper.name}...")
            jobs_data = scraper.scrape()
            site_report['scraped'] = len(jobs_data)
            
            for job_data in jobs_data:
                try:
                    job, is_new = JobOffer.create_or_update(job_data)
                    
                    if is_new:
                        site_report['new'] += 1
                    else:
                        site_report['updated'] += 1
                        
                except Exception as e:
                    print(f"⚠️  Erreur sur une offre: {str(e)}")
                    site_report['errors'] += 1
                    continue
            
            # Commit par site
            db.session.commit()
            
        except Exception as e:
            print(f"❌ Erreur avec {scraper.name}: {str(e)}")
            db.session.rollback()
            site_report['errors'] += 1
        
        return site_report
    
    def scrape_site_by_name(self, site_name: str) -> Dict:
        """Scrape un site spécifique par son nom"""
        scraper = next((s for s in self.scrapers if s.name.lower() == site_name.lower()), None)
        
        if not scraper:
            return {'error': f'Site {site_name} non trouvé'}
        
        site_report = self._scrape_site(scraper)
        
        try:
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            site_report['errors'] += 1
        
        return {
            'site': site_name,
            'report': site_report,
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
        }
    
    def get_available_scrapers(self) -> List[str]:
        """Retourne la liste des scrapers disponibles"""
        return [scraper.name for scraper in self.scrapers]
    
    def mark_old_jobs_inactive(self, days: int = 90):
        """Marque les offres anciennes comme inactives"""
        from datetime import datetime, timedelta
        
        cutoff_date = datetime.now() - timedelta(days=days)
        
        updated = JobOffer.query.filter(
            JobOffer.updated_at < cutoff_date,
            JobOffer.is_active == True
        ).update({'is_active': False})
        
        db.session.commit()
        
        return {
            'marked_inactive': updated,
            'cutoff_date': cutoff_date.isoformat()
        }