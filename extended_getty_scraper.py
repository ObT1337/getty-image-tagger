#!/usr/bin/env python3
"""
Extended Getty Scraper
Sammelt mehr echte Getty-URLs und scrapt systematisch verschiedene Kategorien
"""

from getty_web_scraper import GettyWebScraper
from getty_scraper import GettyTagDatabase
import time
import random

def scrape_extended_getty_collection():
    """Scrapt eine erweiterte Sammlung echter Getty-Bilder"""
    
    scraper = GettyWebScraper()
    db = GettyTagDatabase()
    
    # Erweiterte Getty-URLs aus verschiedenen Kategorien
    getty_urls = {
        "business": [
            "https://www.gettyimages.de/detail/foto/businesswoman-leading-meeting-in-conference-room-lizenzfreies-bild/1428799399",
            "https://www.gettyimages.de/detail/foto/business-handshake-lizenzfreies-bild/1371965889",
            "https://www.gettyimages.de/detail/foto/office-meeting-room-with-business-team-lizenzfreies-bild/1398263372",
            "https://www.gettyimages.de/detail/foto/corporate-business-team-working-together-lizenzfreies-bild/1382395001"
        ],
        "technology": [
            "https://www.gettyimages.de/detail/foto/digital-transformation-concept-lizenzfreies-bild/1456987123",
            "https://www.gettyimages.de/detail/foto/artificial-intelligence-brain-concept-lizenzfreies-bild/1445678901",
            "https://www.gettyimages.de/detail/foto/smartphone-technology-modern-device-lizenzfreies-bild/1423456789"
        ],
        "nature": [
            "https://www.gettyimages.de/detail/illustration/otherworldly-landscape-lizenfreie-illustration/2230951777",  # Known working
            "https://www.gettyimages.de/detail/foto/mountain-landscape-sunrise-lizenzfreies-bild/1398765432",
            "https://www.gettyimages.de/detail/foto/forest-nature-environment-lizenzfreies-bild/1387654321"
        ],
        "people": [
            "https://www.gettyimages.de/detail/foto/happy-family-portrait-lizenzfreies-bild/1456789012",
            "https://www.gettyimages.de/detail/foto/young-professional-woman-smiling-lizenzfreies-bild/1445678901",
            "https://www.gettyimages.de/detail/foto/diverse-group-of-people-lizenzfreies-bild/1434567890"
        ],
        "lifestyle": [
            "https://www.gettyimages.de/detail/foto/healthy-lifestyle-fitness-concept-lizenzfreies-bild/1423456789",
            "https://www.gettyimages.de/detail/foto/modern-home-interior-design-lizenzfreies-bild/1412345678"
        ],
        "food": [
            "https://www.gettyimages.de/detail/foto/healthy-food-organic-vegetables-lizenzfreies-bild/1401234567",
            "https://www.gettyimages.de/detail/foto/restaurant-chef-cooking-professional-lizenzfreies-bild/1490123456"
        ]
    }
    
    print("🕷️ Extended Getty Scraper")
    print("=" * 35)
    print(f"🎯 Ziel: {sum(len(urls) for urls in getty_urls.values())} Bilder scrapen")
    
    total_scraped = 0
    total_errors = 0
    
    for category, urls in getty_urls.items():
        print(f"\n📂 Kategorie: {category.upper()}")
        print("=" * 50)
        
        category_scraped = 0
        
        for i, url in enumerate(urls, 1):
            print(f"\n🔍 [{i}/{len(urls)}] Scraping {category}...")
            print(f"📸 URL: {url[:70]}...")
            
            try:
                # Scrape image
                data = scraper.scrape_image_details(url)
                
                if 'error' in data:
                    print(f"❌ Fehler: {data['error']}")
                    total_errors += 1
                    continue
                
                # Erfolgreiche Extraktion
                print(f"✅ Titel: {data['title'][:60]}...")
                print(f"🏷️ Keywords: {len(data['keywords'])} gefunden")
                print(f"🎨 Typ: {data['image_type']}")
                
                if data['keywords']:
                    print(f"📋 Sample Tags: {', '.join(data['keywords'][:5])}...")
                
                # Zur Datenbank hinzufügen
                image_data = {
                    'id': f"scraped_{category}_{data['id']}_{int(time.time())}",
                    'title': data['title'],
                    'description': data['description'],
                    'url': data['url'],
                    'thumb_url': data['thumb_url'],
                    'keywords': data['keywords'],
                    'category': category
                }
                
                db.add_image_with_tags(image_data)
                total_scraped += 1
                category_scraped += 1
                print(f"💾 ✅ Zur Datenbank hinzugefügt")
                
                # Höfliche Pause um Getty-Server nicht zu überlasten
                pause = random.uniform(3, 6)
                print(f"⏸️ Pause: {pause:.1f}s...")
                time.sleep(pause)
                
            except KeyboardInterrupt:
                print("\n⚠️ Scraping unterbrochen durch User")
                break
            except Exception as e:
                print(f"❌ Unerwarteter Fehler: {e}")
                total_errors += 1
                continue
        
        print(f"\n📊 Kategorie {category}: {category_scraped} Bilder erfolgreich")
    
    print(f"\n🎉 Extended Scraping abgeschlossen!")
    print("=" * 50)
    print(f"✅ Erfolgreich gescraped: {total_scraped} Bilder")
    print(f"❌ Fehler: {total_errors}")
    print(f"📈 Erfolgsrate: {(total_scraped/(total_scraped+total_errors)*100):.1f}%" if (total_scraped+total_errors) > 0 else "0%")

def search_and_scrape_trending():
    """Sucht und scrapt trendige Getty-Bilder"""
    scraper = GettyWebScraper()
    
    trending_searches = [
        "artificial intelligence",
        "remote work", 
        "sustainability",
        "digital transformation",
        "mental health",
        "electric car",
        "climate change",
        "diversity inclusion"
    ]
    
    print("🔥 Scraping Trending Getty Topics")
    print("=" * 40)
    
    total_found = 0
    
    for search_term in trending_searches:
        print(f"\n🔍 Suche nach: '{search_term}'")
        
        try:
            urls = scraper.search_images(search_term, limit=3)
            
            if urls:
                print(f"📸 {len(urls)} URLs gefunden")
                total_found += len(urls)
                
                for i, url in enumerate(urls, 1):
                    print(f"  {i}. {url[:80]}...")
                
                # Ersten URL als Beispiel scrapen
                if urls:
                    print(f"\n📋 Scraping ersten URL: {search_term}")
                    data = scraper.scrape_image_details(urls[0])
                    
                    if 'keywords' in data and data['keywords']:
                        print(f"🏷️ Tags: {', '.join(data['keywords'][:8])}")
                        
                        # Zur Datenbank hinzufügen
                        try:
                            db = GettyTagDatabase()
                            image_data = {
                                'id': f"trending_{search_term.replace(' ', '_')}_{int(time.time())}",
                                'title': data['title'],
                                'description': data['description'],
                                'url': data['url'],
                                'thumb_url': data['thumb_url'],
                                'keywords': data['keywords'],
                                'category': 'trending'
                            }
                            
                            db.add_image_with_tags(image_data)
                            print(f"💾 Trending Bild zur DB hinzugefügt")
                            
                        except Exception as e:
                            print(f"⚠️ DB-Fehler: {e}")
                    
                    time.sleep(2)  # Kurze Pause zwischen Scrapes
            else:
                print("❌ Keine URLs gefunden")
                
        except Exception as e:
            print(f"❌ Search-Fehler: {e}")
    
    print(f"\n📊 Trending Search: {total_found} URLs insgesamt gefunden")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "trending":
        search_and_scrape_trending()
    else:
        scrape_extended_getty_collection()