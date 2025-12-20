"""
Script de test pour l'API
Usage: python test_api.py
"""
import requests
import json
from time import sleep

BASE_URL = "http://localhost:5000"

def print_section(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print('='*60)

def test_home():
    print_section("1. Test Route d'Accueil")
    response = requests.get(f"{BASE_URL}/")
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2, ensure_ascii=False))

def test_scraping():
    print_section("2. Test Scraping Complet")
    print("⏳ Lancement du scraping (peut prendre 30-60 secondes)...")
    response = requests.post(f"{BASE_URL}/api/jobs/scrape")
    print(f"Status: {response.status_code}")
    data = response.json()
    print(json.dumps(data, indent=2, ensure_ascii=False))
    
    if data.get('success'):
        report = data.get('report', {})
        print(f"\n📊 Résumé:")
        print(f"   • Total scrapé: {report.get('total_scraped', 0)}")
        print(f"   • Nouvelles offres: {report.get('new_jobs', 0)}")
        print(f"   • Mises à jour: {report.get('updated_jobs', 0)}")
        print(f"   • Erreurs: {report.get('errors', 0)}")

def test_get_jobs():
    print_section("3. Test Récupération Offres")
    response = requests.get(f"{BASE_URL}/api/jobs")
    print(f"Status: {response.status_code}")
    data = response.json()
    
    if data.get('success'):
        print(f"✅ Nombre d'offres: {data.get('count', 0)}")
        print(f"   From cache: {data.get('from_cache', False)}")
        
        if data.get('data') and len(data['data']) > 0:
            print(f"\n📋 Exemple d'offre:")
            job = data['data'][0]
            print(f"   • Titre: {job.get('titre')}")
            print(f"   • Entreprise: {job.get('entreprise')}")
            print(f"   • Localisation: {job.get('localisation')}")
            print(f"   • Site: {job.get('site_source')}")
    else:
        print("❌ Erreur:", data)

def test_filter():
    print_section("4. Test Filtrage")
    
    # Test filtre par région
    print("\n🔍 Filtre: région=Cotonou")
    response = requests.get(f"{BASE_URL}/api/jobs/filter?region=Cotonou")
    data = response.json()
    print(f"   Résultats: {data.get('count', 0)} offres")
    
    # Test filtre par domaine
    print("\n🔍 Filtre: domaine=informatique")
    response = requests.get(f"{BASE_URL}/api/jobs/filter?domaine=informatique")
    data = response.json()
    print(f"   Résultats: {data.get('count', 0)} offres")

def test_search():
    print_section("5. Test Recherche")
    keyword = "développeur"
    print(f"🔍 Recherche: '{keyword}'")
    response = requests.get(f"{BASE_URL}/api/jobs/search?q={keyword}")
    data = response.json()
    
    if data.get('success'):
        print(f"   Résultats: {data.get('count', 0)} offres")
        
        if data.get('data') and len(data['data']) > 0:
            print(f"\n   Premiers résultats:")
            for job in data['data'][:3]:
                print(f"   • {job.get('titre')} - {job.get('entreprise')}")
    else:
        print(f"   Aucun résultat pour '{keyword}'")

def test_stats():
    print_section("6. Test Statistiques")
    response = requests.get(f"{BASE_URL}/api/jobs/stats")
    data = response.json()
    
    if data.get('success'):
        stats = data.get('data', {})
        print(f"📊 Statistiques:")
        print(f"   • Total actif: {stats.get('total_active', 0)}")
        print(f"   • Total all: {stats.get('total_all', 0)}")
        print(f"   • Récentes (24h): {stats.get('recent_24h', 0)}")
        
        print(f"\n   Par site:")
        for site, count in stats.get('by_site', {}).items():
            print(f"      - {site}: {count}")
        
        print(f"\n   Par localisation:")
        for loc, count in list(stats.get('by_location', {}).items())[:5]:
            print(f"      - {loc}: {count}")

def test_scrapers_list():
    print_section("7. Test Liste Scrapers")
    response = requests.get(f"{BASE_URL}/api/jobs/scrapers")
    data = response.json()
    
    if data.get('success'):
        print("🔧 Scrapers disponibles:")
        for scraper in data.get('scrapers', []):
            print(f"   • {scraper}")

def main():
    print("\n" + "="*60)
    print("  🧪 TESTS API SCRAPER D'EMPLOI")
    print("="*60)
    print(f"\n🌐 Base URL: {BASE_URL}")
    print("⚠️  Assurez-vous que l'API est lancée (python run.py)\n")
    
    try:
        # Tests
        test_home()
        sleep(1)
        
        test_scrapers_list()
        sleep(1)
        
        test_scraping()
        sleep(2)
        
        test_get_jobs()
        sleep(1)
        
        test_filter()
        sleep(1)
        
        test_search()
        sleep(1)
        
        test_stats()
        
        print("\n" + "="*60)
        print("  ✅ TOUS LES TESTS TERMINÉS")
        print("="*60 + "\n")
        
    except requests.exceptions.ConnectionError:
        print("\n❌ ERREUR: Impossible de se connecter à l'API")
        print("   Vérifiez que l'API est lancée sur http://localhost:5000\n")
    except Exception as e:
        print(f"\n❌ ERREUR: {str(e)}\n")

if __name__ == "__main__":
    main()