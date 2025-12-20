"""
Module des routes API
"""
from app.routes.jobs import jobs_bp
# from app.routes.stats import stats_bp

def register_routes(app):
    """Enregistre tous les blueprints dans l'application Flask"""
    app.register_blueprint(jobs_bp)
    # app.register_blueprint(stats_bp)
    
    # Route racine pour vérifier que l'API fonctionne
    @app.route('/')
    def index():
        return {
            'success': True,
            'message': 'API Scraper d\'Emploi - Bénin',
            'version': '1.0',
            'endpoints': {
                'jobs': '/api/jobs',
                'stats': '/api/stats',
                'docs': '/api/docs'
            }
        }
    
    @app.route('/health')
    def health():
        """Endpoint de santé pour monitoring"""
        return {
            'status': 'healthy',
            'service': 'job-scraper-api'
        }

__all__ = ['register_routes', 'jobs_bp', 'stats_bp']