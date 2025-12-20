"""
Script de test pour tous les scrapers
Usage: python tests/test_scrapers.py
"""

import sys
import os

# Ajouter le dossier parent au PYTHONPATH
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.scrapers import (
    EmploiBeninScraper,
    WiijobScraper,
    BJEmploiScraper,
    JobBeninScraper
)


def print_separator(char="=", length=60):
    """Affiche un séparateur"""
    print(f"\n{char * length}\n")


def test_scraper(scraper_class, name):
    """Teste un scraper individuel"""
    print(f"🔍 Test du scraper: {name}")
    print_separator("-", 60)
    
    try:
        scraper = scraper_class()
        print(f"📌 URL: {scraper.base_url}")
        print(f"⏳ Scraping en cours...")
        
        jobs = scraper.scrape()
        
        print(f"\n✅ Résultat:")
        print(f"   • Offres trouvées: {len(jobs)}")
        
        if jobs:
            print(f"\n📋 Exemple d'offres (max 3):")
            for i, job in enumerate(jobs[:3], 1):
                print(f"\n   Offre #{i}:")
                print(f"   • Titre: {job.get('titre', 'N/A')}")
                print(f"   • Entreprise: {job.get('entreprise', 'N/A')}")
                print(f"   • Localisation: {job.get('localisation', 'N/A')}")
                print(f"   • Lien: {job.get('lien', 'N/A')[:80]}...")
        else:
            print(f"\n⚠️  Aucune offre trouvée!")
        
        return True, len(jobs)
    
    except Exception as e:
        print(f"\n❌ Erreur: {str(e)}")
        import traceback
        print(traceback.format_exc())
        return False, 0


def main():
    """Fonction principale"""
    print_separator("=", 60)
    print("  🧪 TEST DES SCRAPERS - EDUC PRIME SCRAPPER")
    print_separator("=", 60)
    
    # Créer le contexte Flask
    app = create_app()
    
    scrapers_to_test = [
        (EmploiBeninScraper, "EmploiBenin"),
        (WiijobScraper, "Wiijob"),
        (BJEmploiScraper, "BJemploi"),
        (JobBeninScraper, "JobBenin")
    ]
    
    results = []
    
    with app.app_context():
        for scraper_class, name in scrapers_to_test:
            success, count = test_scraper(scraper_class, name)
            results.append((name, success, count))
            print_separator("=", 60)
    
    # Résumé final
    print("\n" + "=" * 60)
    print("  📊 RÉSUMÉ DES TESTS")
    print("=" * 60)
    
    total_jobs = 0
    success_count = 0
    
    for name, success, count in results:
        status = "✅ OK" if success else "❌ ÉCHEC"
        print(f"\n{name:20} {status:10} {count:3} offres")
        
        if success:
            success_count += 1
            total_jobs += count
    
    print(f"\n{'─' * 60}")
    print(f"Scrapers fonctionnels: {success_count}/{len(scrapers_to_test)}")
    print(f"Total d'offres:        {total_jobs}")
    print("=" * 60 + "\n")
    
    # Code de sortie
    if success_count == len(scrapers_to_test):
        print("✅ Tous les scrapers fonctionnent correctement!")
        sys.exit(0)
    elif success_count > 0:
        print("⚠️  Certains scrapers ont échoué.")
        sys.exit(1)
    else:
        print("❌ Tous les scrapers ont échoué!")
        sys.exit(2)


if __name__ == "__main__":
    main()