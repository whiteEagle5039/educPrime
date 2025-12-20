"""
Service pour la gestion des offres d'emploi (requêtes, filtres, etc.)
"""
from typing import List, Dict, Optional
from sqlalchemy import func, desc
from app.models.job_offer import JobOffer
from app.extensions import db


class JobService:
    """Service de gestion des offres d'emploi"""
    
    @staticmethod
    def get_all_jobs(active_only: bool = True, limit: int = None) -> List[Dict]:
        """Récupère toutes les offres"""
        query = JobOffer.query
        
        if active_only:
            query = query.filter_by(is_active=True)
        
        query = query.order_by(desc(JobOffer.date_scraping))
        
        if limit:
            query = query.limit(limit)
        
        jobs = query.all()
        return [job.to_dict() for job in jobs]
    
    @staticmethod
    def get_job_by_id(job_id: int) -> Optional[Dict]:
        """Récupère une offre par son ID"""
        job = JobOffer.query.get(job_id)
        return job.to_dict() if job else None
    
    @staticmethod
    def filter_jobs(
        region: Optional[str] = None,
        domaine: Optional[str] = None,
        site_source: Optional[str] = None,
        active_only: bool = True
    ) -> List[Dict]:
        """Filtre les offres selon plusieurs critères"""
        query = JobOffer.query
        
        if active_only:
            query = query.filter_by(is_active=True)
        
        if region:
            query = query.filter(JobOffer.localisation.ilike(f'%{region}%'))
        
        if domaine:
            query = query.filter(JobOffer.titre.ilike(f'%{domaine}%'))
        
        if site_source:
            query = query.filter(JobOffer.site_source.ilike(f'%{site_source}%'))
        
        query = query.order_by(desc(JobOffer.date_scraping))
        
        jobs = query.all()
        return [job.to_dict() for job in jobs]
    
    @staticmethod
    def search_jobs(keyword: str, active_only: bool = True) -> List[Dict]:
        """Recherche dans titre et entreprise"""
        query = JobOffer.query
        
        if active_only:
            query = query.filter_by(is_active=True)
        
        search_filter = db.or_(
            JobOffer.titre.ilike(f'%{keyword}%'),
            JobOffer.entreprise.ilike(f'%{keyword}%')
        )
        
        query = query.filter(search_filter).order_by(desc(JobOffer.date_scraping))
        
        jobs = query.all()
        return [job.to_dict() for job in jobs]
    
    @staticmethod
    def get_stats() -> Dict:
        """Retourne des statistiques sur les offres"""
        # Total d'offres actives
        total_active = JobOffer.query.filter_by(is_active=True).count()
        total_all = JobOffer.query.count()
        
        # Par site
        by_site = db.session.query(
            JobOffer.site_source,
            func.count(JobOffer.id).label('count')
        ).filter_by(is_active=True).group_by(JobOffer.site_source).all()
        
        # Par localisation
        by_location = db.session.query(
            JobOffer.localisation,
            func.count(JobOffer.id).label('count')
        ).filter_by(is_active=True).group_by(JobOffer.localisation).all()
        
        # Par entreprise (top 10)
        by_company = db.session.query(
            JobOffer.entreprise,
            func.count(JobOffer.id).label('count')
        ).filter_by(is_active=True)\
         .group_by(JobOffer.entreprise)\
         .order_by(desc('count'))\
         .limit(10).all()
        
        # Offres récentes (dernières 24h)
        from datetime import datetime, timedelta
        yesterday = datetime.now() - timedelta(days=1)
        recent_count = JobOffer.query.filter(
            JobOffer.date_scraping >= yesterday,
            JobOffer.is_active == True
        ).count()
        
        return {
            'total_active': total_active,
            'total_all': total_all,
            'recent_24h': recent_count,
            'by_site': {site: count for site, count in by_site},
            'by_location': {loc: count for loc, count in by_location},
            'top_companies': [
                {'entreprise': comp, 'count': count} 
                for comp, count in by_company
            ]
        }
    
    @staticmethod
    def delete_inactive_jobs(older_than_days: int = 90) -> int:
        """Supprime définitivement les offres inactives anciennes"""
        from datetime import datetime, timedelta
        
        cutoff_date = datetime.now() - timedelta(days=older_than_days)
        
        deleted = JobOffer.query.filter(
            JobOffer.is_active == False,
            JobOffer.updated_at < cutoff_date
        ).delete()
        
        db.session.commit()
        
        return deleted