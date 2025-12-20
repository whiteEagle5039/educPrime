"""
Factory pour créer l'application Flask
"""
from flask import Flask, jsonify
from flask_cors import CORS
from app.config import config
from app.extensions import db, migrate


def create_app(config_name='default'):
    """Crée et configure l'application Flask"""
    
    app = Flask(__name__)
    
    # Configuration
    app.config.from_object(config[config_name])
    
    # CORS
    CORS(app)
    
    # Extensions
    db.init_app(app)
    migrate.init_app(app, db)
    
    # Blueprints
    from app.routes.jobs import jobs_bp
    app.register_blueprint(jobs_bp)
    
    # Route d'accueil
    @app.route('/')
    def home():
        return jsonify({
            'message': 'EducPrime Scraper d\'Offres d\'Emploi - Bénin',
            'version': '2.0',
            'documentation': {
                'jobs': {
                    'GET /api/jobs': 'Récupérer toutes les offres',
                    'GET /api/jobs/<id>': 'Récupérer une offre spécifique',
                    'GET /api/jobs/filter': 'Filtrer (params: region, domaine, site)',
                    'GET /api/jobs/search': 'Rechercher (param: q)',
                    'GET /api/jobs/stats': 'Statistiques',
                    'POST /api/jobs/scrape': 'Lancer scraping complet',
                    'POST /api/jobs/scrape/<site>': 'Scraper un site',
                    'POST /api/jobs/cleanup': 'Nettoyer anciennes offres',
                    'GET /api/jobs/scrapers': 'Liste des scrapers'
                }
            },
            'scrapers': [
                'EmploiBenin',
                'Wiijob',
                'BJemploi',
                'JobBenin',
                'OffresdemploisBJ'  
            ]
        })
    
    # Gestionnaire d'erreurs
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            'success': False,
            'error': 'Route non trouvée'
        }), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({
            'success': False,
            'error': 'Erreur serveur interne'
        }), 500
    
    return app