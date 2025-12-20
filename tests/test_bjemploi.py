"""
Test du scraper BJemploi optimisé
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.scrapers.bjemploi import BJEmploiScraper


def main():
    print("=" * 70)
    print("  🧪 TEST SCRAPER BJEMPLOI")
    print("=" * 70)
    
    app = create_app()
    
    with app.app_context():
        scraper = BJEmploiScraper()
        
        print(f"\n📌 Scraper: {scraper.name}")
        print(f"🌐 Base URL: {scraper.base_url}")
        print(f"🔗 Search URL: {scraper.search_url}")
        
        print("\n" + "-" * 70)
        print("⏳ Lancement du scraping...\n")
        
        jobs = scraper.scrape()
        
        print("\n" + "-" * 70)
        
        if jobs:
            print(f"✅ {len(jobs)} offres trouvées\n")
            
            # Afficher les 5 premières
            print("📋 Aperçu des offres:\n")
            for i, job in enumerate(jobs[:5], 1):
                print(f"{i}. {job['titre']}")
                print(f"   🏢 Entreprise: {job['entreprise']}")
                print(f"   📍 Localisation: {job['localisation']}")
                
                if 'secteur' in job:
                    print(f"   🏷️  Secteur: {job['secteur']}")
                
                if 'type_contrat' in job:
                    print(f"   📄 Contrat: {job['type_contrat']}")
                
                if 'date_publication' in job:
                    print(f"   📅 Publié: {job['date_publication']}")
                
                if 'date_cloture' in job:
                    print(f"   ⏰ Expire: {job['date_cloture']}")
                
                print(f"   🔗 Lien: {job['lien'][:70]}...\n")
            
            # Statistiques
            print("-" * 70)
            print("📊 Statistiques:\n")
            
            # Localisations
            locs = {}
            for job in jobs:
                loc = job['localisation']
                locs[loc] = locs.get(loc, 0) + 1
            
            print("🌍 Top 5 Localisations:")
            for loc, count in sorted(locs.items(), key=lambda x: -x[1])[:5]:
                print(f"   • {loc}: {count}")
            
            # Secteurs
            if any('secteur' in job for job in jobs):
                print("\n🏷️  Top 5 Secteurs:")
                secteurs = {}
                for job in jobs:
                    if 'secteur' in job:
                        s = job['secteur']
                        secteurs[s] = secteurs.get(s, 0) + 1
                
                for secteur, count in sorted(secteurs.items(), key=lambda x: -x[1])[:5]:
                    print(f"   • {secteur}: {count}")
            
            print("\n" + "=" * 70)
            print("✅ Le scraper BJemploi fonctionne parfaitement!")
            return True
        
        else:
            print("❌ Aucune offre trouvée")
            return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)