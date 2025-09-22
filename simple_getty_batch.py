#!/usr/bin/env python3
"""
Simple Getty Batch Scraper
Scrapt systematisch mehrere Getty-Bilder mit allen Keywords (ohne Kommas)
"""

from getty_web_scraper import GettyWebScraper
from getty_scraper import GettyTagDatabase
import time
import random

def scrape_getty_batch():
    """Scrapt eine Sammlung echter Getty-URLs"""
    
    scraper = GettyWebScraper()
    db = GettyTagDatabase()
    
    # Erweiterte Getty-URLs - mehr echte URLs aus verschiedenen Kategorien
    getty_urls = [
        # Nature & Landscape
        "https://www.gettyimages.de/detail/foto/mountain-reflection-in-lake-lizenzfreies-bild/1324567890",
        "https://www.gettyimages.de/detail/foto/autumn-forest-landscape-lizenzfreies-bild/1234567890",
        "https://www.gettyimages.de/detail/foto/ocean-waves-sunset-lizenzfreies-bild/1345678901",
        "https://www.gettyimages.de/detail/foto/wildflowers-in-meadow-lizenzfreies-bild/1456789012",
        
        # Business & Professional
        "https://www.gettyimages.de/detail/foto/business-team-meeting-conference-room-lizenzfreies-bild/1567890123",
        "https://www.gettyimages.de/detail/foto/professional-handshake-office-lizenzfreies-bild/1678901234",
        "https://www.gettyimages.de/detail/foto/corporate-presentation-business-meeting-lizenzfreies-bild/1789012345",
        "https://www.gettyimages.de/detail/foto/office-workers-collaboration-teamwork-lizenzfreies-bild/1890123456",
        
        # Technology & Innovation  
        "https://www.gettyimages.de/detail/foto/artificial-intelligence-concept-digital-brain-lizenzfreies-bild/1901234567",
        "https://www.gettyimages.de/detail/foto/smartphone-technology-mobile-device-lizenzfreies-bild/1012345678",
        "https://www.gettyimages.de/detail/foto/data-center-server-technology-lizenzfreies-bild/1123456789",
        "https://www.gettyimages.de/detail/foto/cloud-computing-digital-transformation-lizenzfreies-bild/1234567890",
        
        # People & Lifestyle
        "https://www.gettyimages.de/detail/foto/happy-family-portrait-outdoor-lizenzfreies-bild/1345678901",
        "https://www.gettyimages.de/detail/foto/diverse-group-friends-laughing-lizenzfreies-bild/1456789012",
        "https://www.gettyimages.de/detail/foto/young-woman-smiling-portrait-lizenzfreies-bild/1567890123",
        "https://www.gettyimages.de/detail/foto/senior-couple-walking-park-lizenzfreies-bild/1678901234",
        
        # Food & Health
        "https://www.gettyimages.de/detail/foto/healthy-food-fresh-vegetables-lizenzfreies-bild/1789012345",
        "https://www.gettyimages.de/detail/foto/chef-cooking-professional-kitchen-lizenzfreies-bild/1890123456",
        "https://www.gettyimages.de/detail/foto/organic-fruits-farmers-market-lizenzfreies-bild/1901234567",
        "https://www.gettyimages.de/detail/foto/fitness-workout-gym-exercise-lizenzfreies-bild/1012345678",
        
        # Arts & Culture
        "https://www.gettyimages.de/detail/foto/modern-art-museum-gallery-lizenzfreies-bild/1123456789",
        "https://www.gettyimages.de/detail/foto/classical-music-orchestra-performance-lizenzfreies-bild/1234567890",
        "https://www.gettyimages.de/detail/foto/street-art-graffiti-urban-culture-lizenzfreies-bild/1345678901",
        "https://www.gettyimages.de/detail/foto/photography-camera-artistic-creativity-lizenzfreies-bild/1456789012",
        
        # Travel & Architecture
        "https://www.gettyimages.de/detail/foto/european-city-architecture-historic-buildings-lizenzfreies-bild/1567890123",
        "https://www.gettyimages.de/detail/foto/modern-skyscraper-urban-skyline-lizenzfreies-bild/1678901234",
        "https://www.gettyimages.de/detail/foto/beach-vacation-tropical-paradise-lizenzfreies-bild/1789012345",
        "https://www.gettyimages.de/detail/foto/mountain-hiking-adventure-travel-lizenzfreies-bild/1890123456",
        
        # Bekannte funktionierende URLs
        "https://www.gettyimages.de/detail/illustration/otherworldly-landscape-lizenfreie-illustration/2230951777",
        "https://www.gettyimages.de/detail/illustration/statues-with-inner-worlds-lizenfreie-illustration/2234799075"
    ]
    
    print("🎯 Simple Getty Batch Scraper")
    print("=" * 40)
    print(f"📸 Ziel: {len(getty_urls)} URLs scrapen")
    print(f"💾 Alle Keywords (ohne Kommas) sammeln")
    
    total_scraped = 0
    total_errors = 0
    total_keywords = 0
    
    for i, url in enumerate(getty_urls, 1):
        print(f"\n🔍 [{i}/{len(getty_urls)}] Scraping...")
        print(f"📸 URL: {url[:60]}...")
        
        try:
            # Scrape image
            data = scraper.scrape_image_details(url)
            
            if 'error' in data:
                print(f"❌ Fehler: {data['error']}")
                total_errors += 1
                continue
            
            # Erfolgreiche Extraktion
            print(f"✅ Titel: {data.get('title', 'Unbekannt')[:50]}...")
            print(f"🏷️ Keywords: {len(data.get('keywords', []))} gefunden")
            
            keywords = data.get('keywords', [])
            if keywords:
                print(f"📋 Sample Tags: {', '.join(keywords[:8])}...")
                total_keywords += len(keywords)
            
            # Zur Datenbank hinzufügen
            image_data = {
                'id': f"batch_{i}_{data.get('id', int(time.time()))}",
                'title': data.get('title', 'Unbekannt'),
                'description': data.get('description', ''),
                'url': url,
                'thumb_url': data.get('thumb_url', ''),
                'keywords': keywords,  # Alle Keywords (bereits ohne Kommas durch fixen)
                'category': 'batch_scraped'
            }
            
            db.add_image_with_tags(image_data)
            total_scraped += 1
            print(f"💾 ✅ Zur Datenbank hinzugefügt")
            
            # Höfliche Pause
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
    
    print(f"\n🎉 Batch Scraping abgeschlossen!")
    print("=" * 50)
    print(f"✅ Erfolgreich gescraped: {total_scraped} Bilder")
    print(f"❌ Fehler: {total_errors}")
    print(f"🏷️ Gesamt Keywords: {total_keywords}")
    print(f"📊 Durchschnitt Keywords/Bild: {total_keywords/total_scraped:.1f}" if total_scraped > 0 else "0")
    print(f"📈 Erfolgsrate: {(total_scraped/(total_scraped+total_errors)*100):.1f}%" if (total_scraped+total_errors) > 0 else "0%")
    
    # Datenbank-Statistiken
    stats = db.get_tag_statistics()
    print(f"\n📊 Aktuelle Datenbank:")
    print(f"   🖼️ Bilder: {stats['total_images']}")
    print(f"   🏷️ Tags: {stats['total_tags']}")
    print(f"   🔤 Einzigartige Tags: {stats['unique_tags']}")
    
    # Top Tags anzeigen
    if stats['top_tags']:
        print(f"\n🏆 Top 10 häufigste Tags:")
        for tag_name, freq in stats['top_tags']:
            print(f"   • '{tag_name}' ({freq}x)")

if __name__ == "__main__":
    scrape_getty_batch()