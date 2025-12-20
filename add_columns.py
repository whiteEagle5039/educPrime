"""
Script de migration manuel pour ajouter les nouvelles colonnes
Exécuter avec: python add_columns.py
"""
from app import create_app, db
from sqlalchemy import text

def add_columns():
    """Ajoute les colonnes manquantes à la table job_offers"""
    
    app = create_app()
    
    with app.app_context():
        print("=" * 70)
        print("🔧 MIGRATION MANUELLE - Ajout des colonnes")
        print("=" * 70)
        
        # Liste des colonnes à ajouter
        columns_to_add = [
            ("date_cloture", "DATE"),
            ("secteur", "VARCHAR(100)"),
            ("type_contrat", "VARCHAR(100)"),
            ("diplome", "VARCHAR(100)")
        ]
        
        for column_name, column_type in columns_to_add:
            try:
                print(f"\n➡️  Ajout de la colonne '{column_name}'...")
                
                # Vérifier si la colonne existe déjà
                inspector = db.inspect(db.engine)
                columns = [col['name'] for col in inspector.get_columns('job_offers')]
                
                if column_name in columns:
                    print(f"   ⚠️  La colonne '{column_name}' existe déjà, ignorée")
                    continue
                
                # Ajouter la colonne
                sql = f"ALTER TABLE job_offers ADD COLUMN {column_name} {column_type}"
                db.session.execute(text(sql))
                db.session.commit()
                
                print(f"   ✅ Colonne '{column_name}' ajoutée avec succès")
                
            except Exception as e:
                print(f"   ❌ Erreur pour '{column_name}': {str(e)}")
                db.session.rollback()
                # Continuer avec les autres colonnes
        
        print("\n" + "=" * 70)
        print("✅ MIGRATION TERMINÉE")
        print("=" * 70)
        
        # Vérifier le résultat
        print("\n📊 Vérification des colonnes de la table job_offers:")
        inspector = db.inspect(db.engine)
        columns = inspector.get_columns('job_offers')
        
        print("\nColonnes disponibles:")
        for col in columns:
            print(f"  • {col['name']:<20} - {col['type']}")
        
        print("\n" + "=" * 70)
        print("🎉 Vous pouvez maintenant relancer le scraping!")
        print("   python run.py")
        print("   curl -X POST http://localhost:5000/api/jobs/scrape")
        print("=" * 70)

if __name__ == "__main__":
    try:
        add_columns()
    except Exception as e:
        print(f"\n❌ ERREUR CRITIQUE: {str(e)}")
        import traceback
        traceback.print_exc()