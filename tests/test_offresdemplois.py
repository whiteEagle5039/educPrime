"""
Test du scraper offresdemplois.bj
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.scrapers.offresdemplois import OffresdemploisBJScraper


def print_separator(char="=", length=70):
    print(f"\n{char * length}\n")


def main():
    print_separator("=", 70)
    print("  🧪 TEST SCRAPER OFFRESDEMPLOIS.BJ")
    print_separator("=", 70)
    
    app = create_app()
    
    with app.app_context():
        scraper = OffresdemploisBJScraper()
        
        print(f"📌 Scraper: {scraper.name}")
        print(f"🌐 Base URL: {scraper.base_url}")
        print(f"🔗 Main URL: {scraper.main_url}")
        
        print_separator("-", 70)
        print("⏳ Lancement du scraping...\n")
        
        jobs = scraper.scrape()
        
        print_separator("-", 70)
        
        if jobs:
            print(f"✅ {len(jobs)} offres trouvées\n")
            
            # Afficher les 10 premières (car il n'y a que ~18 offres)
            print("📋 Aperçu des offres:\n")
            for i, job in enumerate(jobs[:10], 1):
                print(f"{i}. {job['titre']}")
                print(f"   🏢 Entreprise: {job['entreprise']}")
                print(f"   📍 Localisation: {job['localisation']}")
                
                if 'date_publication' in job:
                    print(f"   📅 Publié: {job['date_publication']}")
                
                if 'date_cloture' in job:
                    print(f"   ⏰ Date limite: {job['date_cloture']}")
                
                print(f"   🔗 Lien: {job['lien']}\n")
            
            # Statistiques
            print_separator("-", 70)
            print("📊 Statistiques:\n")
            
            # Localisations
            locs = {}
            for job in jobs:
                loc = job['localisation']
                locs[loc] = locs.get(loc, 0) + 1
            
            print("🌍 Localisations:")
            for loc, count in sorted(locs.items(), key=lambda x: -x[1]):
                print(f"   • {loc}: {count}")
            
            # Dates de publication
            dates_pub = [j.get('date_publication') for j in jobs if 'date_publication' in j]
            if dates_pub:
                print(f"\n📅 Offres avec date de publication: {len(dates_pub)}/{len(jobs)}")
            
            # Dates de clôture
            dates_cloture = [j.get('date_cloture') for j in jobs if 'date_cloture' in j]
            if dates_cloture:
                print(f"⏰ Offres avec date de clôture: {len(dates_cloture)}/{len(jobs)}")
            
            print_separator("=", 70)
            print("✅ Le scraper OffresdemploisBJ fonctionne parfaitement!")
            return True
        
        else:
            print("❌ Aucune offre trouvée")
            print("\n💡 Actions recommandées:")
            print("   1. Vérifier que le site est accessible")
            print("   2. Vérifier la structure HTML du site")
            return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)