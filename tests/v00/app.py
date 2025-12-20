"""
API Flask pour scraper des offres d'emploi au Bénin
Architecture: Scrapers modulaires + Cache + API RESTful
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
from datetime import datetime, timedelta
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import time
from functools import wraps
from typing import List, Dict, Optional
import re

app = Flask(__name__)
CORS(app)

# ===============================
# CONFIGURATION
# ===============================
CACHE_DURATION = timedelta(minutes=30)  # Cache pendant 30 minutes
REQUEST_TIMEOUT = 10
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}

# ===============================
# CACHE SIMPLE EN MÉMOIRE
# ===============================
class SimpleCache:
    def __init__(self):
        self.cache = {}
    
    def get(self, key):
        if key in self.cache:
            data, timestamp = self.cache[key]
            if datetime.now() - timestamp < CACHE_DURATION:
                return data
        return None
    
    def set(self, key, value):
        self.cache[key] = (value, datetime.now())
    
    def clear(self):
        self.cache = {}

cache = SimpleCache()

# ===============================
# MODÈLE DE DONNÉES
# ===============================
class JobOffer:
    """Modèle standardisé pour une offre d'emploi"""
    def __init__(self, titre, entreprise, localisation, site_source, lien, date_publication=None):
        self.titre = titre
        self.entreprise = entreprise
        self.localisation = localisation
        self.site_source = site_source
        self.lien = lien
        self.date_publication = date_publication or datetime.now().strftime("%Y-%m-%d")
    
    def to_dict(self):
        return {
            'titre': self.titre,
            'entreprise': self.entreprise,
            'localisation': self.localisation,
            'site_source': self.site_source,
            'lien': self.lien,
            'date_publication': self.date_publication
        }

# ===============================
# BASE SCRAPER
# ===============================
class BaseScraper:
    """Classe de base pour tous les scrapers"""
    
    def __init__(self, name, base_url):
        self.name = name
        self.base_url = base_url
    
    def fetch_page(self, url):
        """Récupère le contenu HTML d'une page"""
        try:
            response = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
            response.raise_for_status()
            return BeautifulSoup(response.content, 'html.parser')
        except Exception as e:
            print(f"Erreur lors du fetch de {url}: {str(e)}")
            return None
    
    def scrape(self) -> List[JobOffer]:
        """Méthode à implémenter par chaque scraper"""
        raise NotImplementedError

# ===============================
# SCRAPERS SPÉCIFIQUES
# ===============================

class EmploiBeninScraper(BaseScraper):
    """Scraper pour EmploiBenin.com"""
    
    def __init__(self):
        super().__init__("EmploiBenin", "https://www.emploibenin.com")
    
    def scrape(self) -> List[JobOffer]:
        jobs = []
        soup = self.fetch_page(self.base_url)
        
        if not soup:
            return jobs
        
        # Adapter selon la structure réelle du site
        job_cards = soup.find_all('div', class_=['job-item', 'job-card', 'job-listing'])
        
        for card in job_cards[:20]:  # Limiter à 20 offres
            try:
                titre = card.find(['h2', 'h3', 'a'], class_=re.compile('title|job-title'))
                entreprise = card.find(['span', 'div'], class_=re.compile('company|entreprise'))
                localisation = card.find(['span', 'div'], class_=re.compile('location|localisation'))
                lien_tag = card.find('a', href=True)
                
                if titre and lien_tag:
                    jobs.append(JobOffer(
                        titre=titre.get_text(strip=True),
                        entreprise=entreprise.get_text(strip=True) if entreprise else "Non spécifié",
                        localisation=localisation.get_text(strip=True) if localisation else "Bénin",
                        site_source=self.name,
                        lien=urljoin(self.base_url, lien_tag['href'])
                    ))
            except Exception as e:
                continue
        
        return jobs

class WiijobScraper(BaseScraper):
    """Scraper pour Wiijob.com"""
    
    def __init__(self):
        super().__init__("Wiijob", "https://wiijob.com/offres-emploi-localisation/benin/")
    
    def scrape(self) -> List[JobOffer]:
        jobs = []
        soup = self.fetch_page(self.base_url)
        
        if not soup:
            return jobs
        
        job_cards = soup.find_all(['article', 'div'], class_=re.compile('job|offer|annonce'))
        
        for card in job_cards[:20]:
            try:
                titre = card.find(['h2', 'h3', 'a'], class_=re.compile('title|intitule'))
                entreprise = card.find(['span', 'div', 'p'], class_=re.compile('company|entreprise|recruteur'))
                localisation = card.find(['span', 'div'], class_=re.compile('location|ville|localisation'))
                lien_tag = card.find('a', href=True)
                
                if titre and lien_tag:
                    jobs.append(JobOffer(
                        titre=titre.get_text(strip=True),
                        entreprise=entreprise.get_text(strip=True) if entreprise else "Non spécifié",
                        localisation=localisation.get_text(strip=True) if localisation else "Bénin",
                        site_source=self.name,
                        lien=urljoin(self.base_url, lien_tag['href'])
                    ))
            except Exception as e:
                continue
        
        return jobs

class BJEmploiScraper(BaseScraper):
    """Scraper pour BJemploi.com"""
    
    def __init__(self):
        super().__init__("BJemploi", "https://www.bjemploi.com")
    
    def scrape(self) -> List[JobOffer]:
        jobs = []
        soup = self.fetch_page(self.base_url)
        
        if not soup:
            return jobs
        
        job_cards = soup.find_all(['div', 'article'], class_=re.compile('job|post|offre'))
        
        for card in job_cards[:20]:
            try:
                titre = card.find(['h2', 'h3', 'a'])
                entreprise = card.find(text=re.compile('Entreprise|Company', re.I))
                localisation = card.find(text=re.compile('Cotonou|Porto-Novo|Parakou|Bénin', re.I))
                lien_tag = card.find('a', href=True)
                
                if titre and lien_tag:
                    jobs.append(JobOffer(
                        titre=titre.get_text(strip=True),
                        entreprise=entreprise.parent.get_text(strip=True) if entreprise else "Non spécifié",
                        localisation=localisation.strip() if localisation else "Bénin",
                        site_source=self.name,
                        lien=urljoin(self.base_url, lien_tag['href'])
                    ))
            except Exception as e:
                continue
        
        return jobs

class JobBeninScraper(BaseScraper):
    """Scraper pour JobBenin.com"""
    
    def __init__(self):
        super().__init__("JobBenin", "https://jobbenin.com")
    
    def scrape(self) -> List[JobOffer]:
        jobs = []
        soup = self.fetch_page(self.base_url)
        
        if not soup:
            return jobs
        
        job_cards = soup.find_all(['div', 'li'], class_=re.compile('job|vacancy'))
        
        for card in job_cards[:20]:
            try:
                titre = card.find(['h2', 'h3', 'h4'])
                lien_tag = card.find('a', href=True)
                
                if titre and lien_tag:
                    jobs.append(JobOffer(
                        titre=titre.get_text(strip=True),
                        entreprise="Non spécifié",
                        localisation="Bénin",
                        site_source=self.name,
                        lien=urljoin(self.base_url, lien_tag['href'])
                    ))
            except Exception as e:
                continue
        
        return jobs

# ===============================
# GESTIONNAIRE DE SCRAPERS
# ===============================
class ScraperManager:
    """Gère l'exécution de tous les scrapers"""
    
    def __init__(self):
        self.scrapers = [
            EmploiBeninScraper(),
            WiijobScraper(),
            BJEmploiScraper(),
            JobBeninScraper()
        ]
    
    def scrape_all(self) -> List[Dict]:
        """Scrape tous les sites et retourne les offres"""
        all_jobs = []
        
        for scraper in self.scrapers:
            try:
                print(f"Scraping {scraper.name}...")
                jobs = scraper.scrape()
                all_jobs.extend([job.to_dict() for job in jobs])
                time.sleep(1)  # Pause entre les sites
            except Exception as e:
                print(f"Erreur avec {scraper.name}: {str(e)}")
        
        return all_jobs
    
    def filter_jobs(self, jobs: List[Dict], region=None, domaine=None) -> List[Dict]:
        """Filtre les offres par région et/ou domaine"""
        filtered = jobs
        
        if region:
            filtered = [j for j in filtered if region.lower() in j['localisation'].lower()]
        
        if domaine:
            filtered = [j for j in filtered if domaine.lower() in j['titre'].lower()]
        
        return filtered

scraper_manager = ScraperManager()

# ===============================
# ROUTES API
# ===============================

@app.route('/', methods=['GET'])
def home():
    """Route d'accueil avec documentation"""
    return jsonify({
        'message': 'API Scraper d\'Offres d\'Emploi - Bénin',
        'version': '1.0',
        'endpoints': {
            '/api/jobs': 'GET - Récupérer toutes les offres',
            '/api/jobs/refresh': 'POST - Force le rafraîchissement du cache',
            '/api/jobs/filter': 'GET - Filtrer par région et domaine (params: region, domaine)',
            '/api/stats': 'GET - Statistiques des offres'
        }
    })

@app.route('/api/jobs', methods=['GET'])
def get_jobs():
    """Récupère toutes les offres d'emploi (avec cache)"""
    # Vérifier le cache
    cached_jobs = cache.get('all_jobs')
    
    if cached_jobs:
        return jsonify({
            'success': True,
            'count': len(cached_jobs),
            'from_cache': True,
            'data': cached_jobs
        })
    
    # Scraper si pas en cache
    jobs = scraper_manager.scrape_all()
    cache.set('all_jobs', jobs)
    
    return jsonify({
        'success': True,
        'count': len(jobs),
        'from_cache': False,
        'data': jobs
    })

@app.route('/api/jobs/refresh', methods=['POST'])
def refresh_jobs():
    """Force le rafraîchissement du cache"""
    cache.clear()
    jobs = scraper_manager.scrape_all()
    cache.set('all_jobs', jobs)
    
    return jsonify({
        'success': True,
        'message': 'Cache rafraîchi',
        'count': len(jobs),
        'data': jobs
    })

@app.route('/api/jobs/filter', methods=['GET'])
def filter_jobs():
    """Filtre les offres par région et/ou domaine"""
    region = request.args.get('region')
    domaine = request.args.get('domaine')
    
    # Récupérer toutes les offres
    all_jobs = cache.get('all_jobs')
    if not all_jobs:
        all_jobs = scraper_manager.scrape_all()
        cache.set('all_jobs', all_jobs)
    
    # Filtrer
    filtered_jobs = scraper_manager.filter_jobs(all_jobs, region, domaine)
    
    return jsonify({
        'success': True,
        'filters': {
            'region': region,
            'domaine': domaine
        },
        'count': len(filtered_jobs),
        'data': filtered_jobs
    })

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Retourne des statistiques sur les offres"""
    all_jobs = cache.get('all_jobs')
    if not all_jobs:
        all_jobs = scraper_manager.scrape_all()
        cache.set('all_jobs', all_jobs)
    
    # Compter par site
    by_site = {}
    for job in all_jobs:
        site = job['site_source']
        by_site[site] = by_site.get(site, 0) + 1
    
    # Compter par localisation
    by_location = {}
    for job in all_jobs:
        loc = job['localisation']
        by_location[loc] = by_location.get(loc, 0) + 1
    
    return jsonify({
        'success': True,
        'total_jobs': len(all_jobs),
        'by_site': by_site,
        'by_location': by_location
    })

# ===============================
# DÉMARRAGE
# ===============================
if __name__ == '__main__':
    print("🚀 Démarrage de l'API Scraper d'Emploi...")
    print("📍 API disponible sur: http://localhost:5000")
    print("\n📋 Endpoints disponibles:")
    print("  - GET  /api/jobs          : Toutes les offres")
    print("  - POST /api/jobs/refresh  : Rafraîchir le cache")
    print("  - GET  /api/jobs/filter   : Filtrer (params: region, domaine)")
    print("  - GET  /api/stats         : Statistiques")
    
    app.run(debug=True, host='0.0.0.0', port=5000)