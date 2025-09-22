#!/usr/bin/env python3
"""
Batch Getty Scraper
Scrapt mehrere Getty-Bilder für eine große Tag-Datenbank
"""

from getty_web_scraper import GettyWebScraper
from getty_scraper import GettyTagDatabase
import time
import random

def scrape_getty_categories():
    """Scrapt verschiedene Getty-Kategorien für umfassende Tag-Sammlung"""
    
    scraper = GettyWebScraper()
    db = GettyTagDatabase()
    
    # Verschiedene Getty-Kategorien und Beispiel-URLs
    categories = {
        "business": [
            "https://www.gettyimages.de/detail/foto/business-meeting-in-modern-office-lizenzfreies-bild/1157633017",
            "https://www.gettyimages.de/detail/foto/confident-businesswoman-leading-a-meeting-lizenzfreies-bild/1200677016"
        ],
        "nature": [
            "https://www.gettyimages.de/detail/illustration/otherworldly-landscape-lizenfreie-illustration/2230951777",  # User's example
        ],
        "technology": [
            "https://www.gettyimages.de/detail/foto/close-up-of-human-hand-touching-digital-screen-lizenzfreies-bild/1200963803"
        ],
        "people": [
            "https://www.gettyimages.de/detail/foto/portrait-of-smiling-young-woman-lizenzfreies-bild/1200677015"
        ]
    }
    
    print("🕷️ Batch Getty Scraper")
    print("=" * 30)
    
    total_scraped = 0
    
    for category, urls in categories.items():
        print(f"\n📂 Scraping Kategorie: {category.upper()}")
        print("-" * 40)
        
        for url in urls:
            try:
                print(f"📸 Scraping: {url[:50]}...")
                
                # Scrape image
                data = scraper.scrape_image_details(url)
                
                if 'error' in data:
                    print(f"❌ Fehler: {data['error']}")
                    continue
                
                print(f"✅ Titel: {data['title'][:50]}...")
                print(f"🏷️ Keywords: {len(data['keywords'])}")
                
                # Zur Datenbank hinzufügen
                image_data = {
                    'id': f"scraped_{category}_{data['id']}",
                    'title': data['title'],
                    'description': data['description'],
                    'url': data['url'],
                    'thumb_url': data['thumb_url'],
                    'keywords': data['keywords'],
                    'category': category
                }
                
                db.add_image_with_tags(image_data)
                total_scraped += 1
                print(f"💾 Zur Datenbank hinzugefügt")
                
                # Höfliche Pause
                time.sleep(random.uniform(2, 5))
                
            except Exception as e:
                print(f"❌ Fehler beim Scraping: {e}")
                continue
    
    print(f"\n🎉 Batch-Scraping abgeschlossen!")
    print(f"📊 {total_scraped} Bilder erfolgreich gescraped")
    
    # Statistiken anzeigen
    print("\n📈 Datenbank-Statistiken nach Scraping:")
    stats_cmd = "python getty_browser.py --stats"
    print(f"💡 Führe aus: {stats_cmd}")

def find_getty_urls_by_search(query: str, limit: int = 5):
    """Findet Getty-URLs über Suche"""
    scraper = GettyWebScraper()
    
    print(f"🔍 Suche nach Getty-URLs: '{query}'")
    urls = scraper.search_images(query, limit)
    
    if urls:
        print(f"📸 {len(urls)} URLs gefunden:")
        for i, url in enumerate(urls, 1):
            print(f"  {i}. {url}")
        
        # Ersten URL scrapen als Beispiel
        if urls:
            print(f"\n📋 Scrape ersten URL als Beispiel:")
            data = scraper.scrape_image_details(urls[0])
            
            if 'keywords' in data:
                print(f"🏷️ Keywords: {', '.join(data['keywords'][:10])}")
    else:
        print("❌ Keine URLs gefunden")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "search":
        query = input("🔍 Suchbegriff eingeben: ")
        find_getty_urls_by_search(query)
    else:
        scrape_getty_categories()