"""
Export des scrapers - Module complet
"""
from app.scrapers.base_scraper import BaseScraper
from app.scrapers.emploibenin import EmploiBeninScraper
from app.scrapers.wiijob import WiijobScraper
from app.scrapers.bjemploi import BJEmploiScraper
from app.scrapers.jobbenin import JobBeninScraper
from app.scrapers.offresdemplois import OffresdemploisBJScraper
__all__ = [
    'BaseScraper',
    'EmploiBeninScraper',
    'WiijobScraper',
    'BJEmploiScraper',
    'JobBeninScraper',
    'OffresdemploisBJScraper'
]