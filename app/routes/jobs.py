"""
Routes API pour les offres d'emploi
"""
from flask import Blueprint, jsonify, request
from app.services.scraper_service import ScraperService
from app.services.job_service import JobService
from app.utils.cache import cache

jobs_bp = Blueprint('jobs', __name__, url_prefix='/api/jobs')

scraper_service = ScraperService()
job_service = JobService()


@jobs_bp.route('/', methods=['GET'], strict_slashes=False)
def get_all_jobs():
    """GET /api/jobs - Récupère toutes les offres (avec cache)"""
    
    # Vérifier le cache
    cached_jobs = cache.get('all_jobs')
    if cached_jobs:
        return jsonify({
            'success': True,
            'count': len(cached_jobs),
            'from_cache': True,
            'data': cached_jobs
        })
    
    # Récupérer depuis la DB
    jobs = job_service.get_all_jobs()
    cache.set('all_jobs', jobs)
    
    return jsonify({
        'success': True,
        'count': len(jobs),
        'from_cache': False,
        'data': jobs
    })


@jobs_bp.route('/<int:job_id>', methods=['GET'])
def get_job(job_id):
    """GET /api/jobs/<id> - Récupère une offre spécifique"""
    job = job_service.get_job_by_id(job_id)
    
    if not job:
        return jsonify({
            'success': False,
            'error': 'Offre non trouvée'
        }), 404
    
    return jsonify({
        'success': True,
        'data': job
    })


@jobs_bp.route('/filter', methods=['GET'])
def filter_jobs():
    """GET /api/jobs/filter - Filtre les offres"""
    region = request.args.get('region')
    domaine = request.args.get('domaine')
    site = request.args.get('site')
    
    jobs = job_service.filter_jobs(
        region=region,
        domaine=domaine,
        site_source=site
    )
    
    return jsonify({
        'success': True,
        'filters': {
            'region': region,
            'domaine': domaine,
            'site': site
        },
        'count': len(jobs),
        'data': jobs
    })


@jobs_bp.route('/search', methods=['GET'])
def search_jobs():
    """GET /api/jobs/search?q=keyword - Recherche par mot-clé"""
    keyword = request.args.get('q', '')
    
    if not keyword:
        return jsonify({
            'success': False,
            'error': 'Paramètre "q" requis'
        }), 400
    
    jobs = job_service.search_jobs(keyword)
    
    return jsonify({
        'success': True,
        'keyword': keyword,
        'count': len(jobs),
        'data': jobs
    })


@jobs_bp.route('/scrape', methods=['POST'])
def scrape_all():
    """POST /api/jobs/scrape - Lance un scraping complet"""
    cache.clear()  # Vider le cache
    
    report = scraper_service.scrape_and_save_all()
    
    return jsonify({
        'success': True,
        'message': 'Scraping terminé',
        'report': report
    })


@jobs_bp.route('/scrape/<site_name>', methods=['POST'])
def scrape_site(site_name):
    """POST /api/jobs/scrape/<site> - Scrape un site spécifique"""
    cache.clear()
    
    result = scraper_service.scrape_site_by_name(site_name)
    
    if 'error' in result:
        return jsonify({
            'success': False,
            'error': result['error']
        }), 404
    
    return jsonify({
        'success': True,
        'message': f'Scraping de {site_name} terminé',
        'result': result
    })


@jobs_bp.route('/stats', methods=['GET'])
def get_stats():
    """GET /api/jobs/stats - Statistiques des offres"""
    stats = job_service.get_stats()
    
    return jsonify({
        'success': True,
        'data': stats
    })


@jobs_bp.route('/cleanup', methods=['POST'])
def cleanup_old_jobs():
    """POST /api/jobs/cleanup - Nettoie les anciennes offres"""
    days = request.args.get('days', 90, type=int)
    
    # Marquer comme inactives
    inactive_report = scraper_service.mark_old_jobs_inactive(days)
    
    # Supprimer définitivement
    deleted = job_service.delete_inactive_jobs(days)
    
    return jsonify({
        'success': True,
        'message': f'Nettoyage effectué',
        'marked_inactive': inactive_report['marked_inactive'],
        'deleted': deleted,
        'days': days
    })


@jobs_bp.route('/scrapers', methods=['GET'])
def get_scrapers():
    """GET /api/jobs/scrapers - Liste des scrapers disponibles"""
    scrapers = scraper_service.get_available_scrapers()
    
    return jsonify({
        'success': True,
        'scrapers': scrapers
    })