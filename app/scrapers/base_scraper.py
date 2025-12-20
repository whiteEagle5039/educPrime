"""
Classe de base pour tous les scrapers
"""
import requests
from bs4 import BeautifulSoup
from typing import List, Dict
from flask import current_app


class BaseScraper:
    """Classe de base pour tous les scrapers"""
    
    def __init__(self, name: str, base_url: str):
        self.name = name
        self.base_url = base_url
    
    def fetch_page(self, url: str) -> BeautifulSoup:
        """Récupère le contenu HTML d'une page"""
        try:
            headers = {'User-Agent': current_app.config['USER_AGENT']}
            timeout = current_app.config['REQUEST_TIMEOUT']
            
            response = requests.get(url, headers=headers, timeout=timeout)
            response.raise_for_status()
            return BeautifulSoup(response.content, 'html.parser')
        except Exception as e:
            print(f"❌ Erreur fetch {url}: {str(e)}")
            return None
    
    def scrape(self) -> List[Dict]:
        """
        Méthode à implémenter par chaque scraper
        Doit retourner une liste de dictionnaires avec:
        - titre
        - entreprise
        - localisation
        - site_source
        - lien
        - date_publication (optionnel)
        """
        raise NotImplementedError("Chaque scraper doit implémenter scrape()")
    
    def __repr__(self):
        return f'<{self.__class__.__name__} {self.name}>'