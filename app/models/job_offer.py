"""
Modèle de données pour les offres d'emploi
Version mise à jour avec tous les champs des scrapers
"""
from datetime import datetime
from app.extensions import db
import hashlib


class JobOffer(db.Model):
    """Modèle pour une offre d'emploi"""
    
    __tablename__ = 'job_offers'
    
    # Champs principaux
    id = db.Column(db.Integer, primary_key=True)
    job_hash = db.Column(db.String(32), unique=True, nullable=False, index=True)
    titre = db.Column(db.String(255), nullable=False)
    entreprise = db.Column(db.String(255))
    localisation = db.Column(db.String(100), index=True)
    site_source = db.Column(db.String(50), nullable=False, index=True)
    lien = db.Column(db.Text, nullable=False)
    
    # Champs supplémentaires (optionnels)
    secteur = db.Column(db.String(100))           # 🆕 AJOUTÉ
    type_contrat = db.Column(db.String(100))      # 🆕 AJOUTÉ
    diplome = db.Column(db.String(100))           # 🆕 AJOUTÉ
    
    # Dates
    date_publication = db.Column(db.Date)
    date_cloture = db.Column(db.Date)             # 🆕 AJOUTÉ
    date_scraping = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Statut
    is_active = db.Column(db.Boolean, default=True, index=True)
    
    def __init__(self, titre, entreprise, localisation, site_source, lien, 
                 date_publication=None, date_cloture=None, secteur=None, 
                 type_contrat=None, diplome=None, **kwargs):
        """
        Initialise une offre d'emploi
        
        Args:
            titre: Titre du poste
            entreprise: Nom de l'entreprise
            localisation: Lieu du poste
            site_source: Site d'où provient l'offre
            lien: URL de l'offre
            date_publication: Date de publication (optionnel)
            date_cloture: Date limite de candidature (optionnel)
            secteur: Secteur d'activité (optionnel)
            type_contrat: Type de contrat (optionnel)
            diplome: Diplôme requis (optionnel)
            **kwargs: Autres arguments ignorés
        """
        self.titre = titre
        self.entreprise = entreprise
        self.localisation = localisation
        self.site_source = site_source
        self.lien = lien
        self.date_publication = date_publication or datetime.now().date()
        self.date_cloture = date_cloture          # 🆕 AJOUTÉ
        self.secteur = secteur                    # 🆕 AJOUTÉ
        self.type_contrat = type_contrat          # 🆕 AJOUTÉ
        self.diplome = diplome                    # 🆕 AJOUTÉ
        self.job_hash = self.generate_hash()
    
    def generate_hash(self):
        """Génère un hash unique basé sur titre, entreprise et site"""
        content = f"{self.titre.lower().strip()}|{self.entreprise.lower().strip()}|{self.site_source}"
        return hashlib.md5(content.encode('utf-8')).hexdigest()
    
    def to_dict(self):
        """Convertit l'objet en dictionnaire"""
        return {
            'id': self.id,
            'titre': self.titre,
            'entreprise': self.entreprise,
            'localisation': self.localisation,
            'site_source': self.site_source,
            'lien': self.lien,
            'secteur': self.secteur,                                    # 🆕 AJOUTÉ
            'type_contrat': self.type_contrat,                          # 🆕 AJOUTÉ
            'diplome': self.diplome,                                    # 🆕 AJOUTÉ
            'date_publication': self.date_publication.isoformat() if self.date_publication else None,
            'date_cloture': self.date_cloture.isoformat() if self.date_cloture else None,  # 🆕 AJOUTÉ
            'date_scraping': self.date_scraping.isoformat() if self.date_scraping else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'is_active': self.is_active
        }
    
    @staticmethod
    def create_or_update(job_data):
        """
        Crée une nouvelle offre ou met à jour si elle existe déjà
        Retourne: (job_object, is_new)
        """
        # Créer temporairement pour générer le hash
        temp_job = JobOffer(**job_data)
        job_hash = temp_job.generate_hash()
        
        # Chercher si existe déjà
        existing_job = JobOffer.query.filter_by(job_hash=job_hash).first()
        
        if existing_job:
            # Mise à jour
            existing_job.updated_at = datetime.utcnow()
            existing_job.is_active = True
            existing_job.lien = job_data.get('lien', existing_job.lien)
            existing_job.localisation = job_data.get('localisation', existing_job.localisation)
            
            # Mettre à jour les nouveaux champs s'ils sont fournis
            if 'date_cloture' in job_data:                              # 🆕 AJOUTÉ
                existing_job.date_cloture = job_data['date_cloture']
            if 'secteur' in job_data:                                   # 🆕 AJOUTÉ
                existing_job.secteur = job_data['secteur']
            if 'type_contrat' in job_data:                              # 🆕 AJOUTÉ
                existing_job.type_contrat = job_data['type_contrat']
            if 'diplome' in job_data:                                   # 🆕 AJOUTÉ
                existing_job.diplome = job_data['diplome']
            
            return existing_job, False
        else:
            # Nouvelle offre
            new_job = JobOffer(**job_data)
            db.session.add(new_job)
            return new_job, True
    
    def __repr__(self):
        return f'<JobOffer {self.titre} - {self.entreprise}>'