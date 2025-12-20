"""
Système de cache simple en mémoire
"""
from datetime import datetime
from flask import current_app


class SimpleCache:
    """Cache simple en mémoire avec expiration"""
    
    def __init__(self):
        self.cache = {}
    
    def get(self, key):
        """Récupère une valeur du cache si elle n'a pas expiré"""
        if key in self.cache:
            data, timestamp = self.cache[key]
            cache_duration = current_app.config['CACHE_DURATION']
            
            if datetime.now() - timestamp < cache_duration:
                return data
            else:
                # Expirée, on la supprime
                del self.cache[key]
        
        return None
    
    def set(self, key, value):
        """Stocke une valeur dans le cache avec timestamp"""
        self.cache[key] = (value, datetime.now())
    
    def delete(self, key):
        """Supprime une clé spécifique du cache"""
        if key in self.cache:
            del self.cache[key]
    
    def clear(self):
        """Vide tout le cache"""
        self.cache = {}
    
    def size(self):
        """Retourne le nombre d'éléments en cache"""
        return len(self.cache)
    
    def keys(self):
        """Retourne les clés en cache"""
        return list(self.cache.keys())


# Instance globale
cache = SimpleCache()