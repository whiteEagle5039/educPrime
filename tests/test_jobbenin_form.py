"""
Script de test pour JobBenin.com avec la vraie structure
"""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.scrapers.jobbenin import JobBeninScraper
import requests
from bs4 import BeautifulSoup


def print_separator(char="=", length=70):
    print(f"\n{char * length}\n")


def test_direct_post_request():
    """Teste directement la requête POST vers JobBenin"""
    print("🔍 Test direct de la requête POST JobBenin")
    print_separator("-", 70)
    
    url = "https://jobbenin.com/recherche-emploi/resultat-de-recherche/"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Content-Type': 'application/x-www-form-urlencoded',
        'Referer': 'https://jobbenin.com/recherche-emploi/',
        'Origin': 'https://jobbenin.com',
    }
    
    # Test avec recherche vide (toutes offres)
    data = {
        'recherche': '',
        'recherche_btn': ''
    }
    
    try:
        print(f"📡 POST vers {url}")
        print(f"📝 Données: {data}")
        
        response = requests.post(url, data=data, headers=headers, timeout=10)
        
        print(f"✅ Status: {response.status_code}")
        print(f"📄 Taille réponse: {len(response.content)} bytes")
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Chercher les offres
            card_cards = soup.find_all('div', class_='card-card')
            job_bx = soup.find_all('div', class_='job-bx')
            
            print(f"\n📊 Éléments trouvés:")
            print(f"   • card-card: {len(card_cards)}")
            print(f"   • job-bx: {len(job_bx)}")
            
            if card_cards:
                print(f"\n🔍 Analyse de la première offre:")
                first_card = card_cards[0]
                
                # Titre
                titre_tag = first_card.find('h4')
                if titre_tag:
                    titre_link = titre_tag.find('a')
                    if titre_link:
                        print(f"   ✅ Titre: {titre_link.get_text(strip=True)}")
                        print(f"   🔗 Lien: {titre_link.get('href', 'N/A')}")
                
                # Localisation
                paragraphs = first_card.find_all('p', class_='text')
                print(f"   📍 Paragraphes trouvés: {len(paragraphs)}")
                for i, p in enumerate(paragraphs, 1):
                    print(f"      P{i}: {p.get_text(strip=True)[:60]}...")
                
                # Date
                date_li = first_card.find('a', class_='job-day')
                if date_li:
                    print(f"   📅 Date: {date_li.get_text(strip=True)}")
                
                # HTML complet (premiers 500 chars)
                print(f"\n📄 HTML de la carte (extrait):")
                print(first_card.prettify()[:500])
            
            return len(card_cards) > 0
        
        else:
            print(f"❌ Erreur HTTP: {response.status_code}")
            return False
    
    except Exception as e:
        print(f"❌ Erreur: {str(e)}")
        import traceback
        print(traceback.format_exc())
        return False


def test_scraper_with_flask():
    """Teste le scraper avec le contexte Flask"""
    print("🔍 Test du scraper JobBenin avec Flask")
    print_separator("-", 70)
    
    app = create_app()
    
    with app.app_context():
        scraper = JobBeninScraper()
        
        print(f"📌 Scraper: {scraper.name}")
        print(f"🌐 Base URL: {scraper.base_url}")
        print(f"🔗 Search URL: {scraper.search_url}")
        
        print_separator("-", 70)
        print("⏳ Lancement du scraping...")
        
        jobs = scraper.scrape()
        
        print_separator("-", 70)
        
        if jobs:
            print(f"✅ {len(jobs)} offres trouvées\n")
            
            # Afficher les 5 premières offres
            print("📋 Aperçu des offres:")
            for i, job in enumerate(jobs[:5], 1):
                print(f"\n{i}. {job['titre']}")
                print(f"   📍 Localisation: {job['localisation']}")
                print(f"   🏢 Entreprise: {job['entreprise']}")
                print(f"   🔗 Lien: {job['lien'][:70]}...")
                if 'date_publication' in job:
                    print(f"   📅 Date: {job['date_publication']}")
            
            # Statistiques
            print_separator("-", 70)
            print("📊 Statistiques:")
            
            locs = {}
            for job in jobs:
                loc = job['localisation']
                locs[loc] = locs.get(loc, 0) + 1
            
            print(f"\n🌍 Localisations:")
            for loc, count in sorted(locs.items(), key=lambda x: -x[1])[:5]:
                print(f"   • {loc}: {count}")
            
            return True
        
        else:
            print("❌ Aucune offre trouvée")
            return False


def test_date_parsing():
    """Teste le parsing des dates françaises"""
    print("🔍 Test du parsing de dates")
    print_separator("-", 70)
    
    app = create_app()
    
    with app.app_context():
        scraper = JobBeninScraper()
        
        test_dates = [
            "20 Mars 2025",
            "25 Mars 2025",
            "15 Avr 2025",
            "26 Avr 2025",
            "21 Avr 2025"
        ]
        
        for date_str in test_dates:
            parsed = scraper._parse_french_date(date_str)
            status = "✅" if parsed else "❌"
            print(f"{status} '{date_str}' -> {parsed}")


def main():
    """Fonction principale"""
    print_separator("=", 70)
    print("  🧪 TEST COMPLET - JOBBENIN AVEC STRUCTURE RÉELLE")
    print_separator("=", 70)
    
    # Test 1: Requête POST directe
    success_post = test_direct_post_request()
    print_separator("=", 70)
    
    if not success_post:
        print("⚠️  La requête POST n'a pas fonctionné comme prévu")
        print("💡 Vérifiez que le site est accessible et que la structure n'a pas changé")
    
    # Test 2: Parsing de dates
    test_date_parsing()
    print_separator("=", 70)
    
    # Test 3: Scraper complet
    success_scraper = test_scraper_with_flask()
    print_separator("=", 70)
    
    # Conclusion
    print("\n🎯 CONCLUSION")
    print_separator("-", 70)
    
    if success_scraper:
        print("✅ Le scraper JobBenin fonctionne parfaitement!")
        print("📊 Il utilise la vraie structure POST du site")
        sys.exit(0)
    else:
        print("❌ Le scraper n'a pas fonctionné")
        print("\n💡 Actions recommandées:")
        print("   1. Vérifier que le site est accessible")
        print("   2. Vérifier que l'URL POST n'a pas changé")
        print("   3. Inspecter les logs ci-dessus pour plus de détails")
        sys.exit(1)


if __name__ == "__main__":
    main()