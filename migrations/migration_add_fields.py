"""
Script de migration pour ajouter les nouveaux champs
À placer dans migrations/versions/ ou exécuter manuellement
"""

# Si vous utilisez Flask-Migrate, générez la migration ainsi :
# flask db migrate -m "Ajout des champs date_cloture, secteur, type_contrat, diplome"
# flask db upgrade

# Si vous devez faire la migration manuellement, voici le SQL :

"""
-- Migration pour SQLite
ALTER TABLE job_offers ADD COLUMN date_cloture DATE;
ALTER TABLE job_offers ADD COLUMN secteur VARCHAR(100);
ALTER TABLE job_offers ADD COLUMN type_contrat VARCHAR(100);
ALTER TABLE job_offers ADD COLUMN diplome VARCHAR(100);

-- Migration pour PostgreSQL
ALTER TABLE job_offers ADD COLUMN date_cloture DATE;
ALTER TABLE job_offers ADD COLUMN secteur VARCHAR(100);
ALTER TABLE job_offers ADD COLUMN type_contrat VARCHAR(100);
ALTER TABLE job_offers ADD COLUMN diplome VARCHAR(100);

-- Migration pour MySQL
ALTER TABLE job_offers 
  ADD COLUMN date_cloture DATE,
  ADD COLUMN secteur VARCHAR(100),
  ADD COLUMN type_contrat VARCHAR(100),
  ADD COLUMN diplome VARCHAR(100);
"""

# Script Python pour migration manuelle si besoin
from app import create_app, db

def migrate():
    """Exécute la migration manuellement"""
    app = create_app()
    
    with app.app_context():
        # Pour SQLite/PostgreSQL/MySQL
        db.engine.execute("""
            ALTER TABLE job_offers ADD COLUMN IF NOT EXISTS date_cloture DATE;
        """)
        db.engine.execute("""
            ALTER TABLE job_offers ADD COLUMN IF NOT EXISTS secteur VARCHAR(100);
        """)
        db.engine.execute("""
            ALTER TABLE job_offers ADD COLUMN IF NOT EXISTS type_contrat VARCHAR(100);
        """)
        db.engine.execute("""
            ALTER TABLE job_offers ADD COLUMN IF NOT EXISTS diplome VARCHAR(100);
        """)
        
        print("✅ Migration réussie!")

if __name__ == "__main__":
    migrate()