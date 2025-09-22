#!/usr/bin/env python3
"""
Getty ID Scraper
Scrapt Getty-Bilder über aufsteigende IDs - viel effizienter als Keyword-Suche!
"""

from getty_web_scraper import GettyWebScraper
from getty_scraper import GettyTagDatabase
import time
import random

class GettyIdScraper:
    def __init__(self):
        self.scraper = GettyWebScraper()
        self.db = GettyTagDatabase()
        
    def scrape_by_id_range(self, start_id: int, target_images: int = 1000, max_consecutive_404s: int = 50):
        """Scrapt Getty-Bilder über aufsteigende IDs"""
        
        print("🔢 Getty ID Scraper")
        print("=" * 40)
        print(f"🎯 Ziel: {target_images} Bilder")
        print(f"🆔 Start-ID: {start_id}")
        print(f"⚠️ Max aufeinanderfolgende 404s: {max_consecutive_404s}")
        
        current_id = start_id
        scraped_count = 0
        consecutive_404s = 0
        total_errors = 0
        
        # Verschiedene URL-Pattern für Getty
        url_patterns = [
            "https://www.gettyimages.de/detail/foto/{id}",
            "https://www.gettyimages.de/detail/illustration/{id}",
            "https://www.gettyimages.de/detail/vektor/{id}",
            "https://www.gettyimages.de/foto/{id}"
        ]
        
        while scraped_count < target_images and consecutive_404s < max_consecutive_404s:
            print(f"\n🔍 ID {current_id} - Progress: {scraped_count}/{target_images}")
            
            # Verschiedene URL-Pattern probieren
            scraped_this_id = False
            
            for pattern in url_patterns:
                if scraped_this_id:
                    break
                    
                url = pattern.format(id=current_id)
                print(f"   📸 Testing: {url[:60]}...")
                
                try:
                    data = self.scraper.scrape_image_details(url)
                    
                    if 'error' in data:
                        if '404' in str(data['error']):
                            print(f"   ❌ 404: ID {current_id} existiert nicht (Pattern: {pattern.split('/')[-2]})")
                            continue
                        else:
                            print(f"   ⚠️ Fehler: {data['error'][:50]}...")
                            total_errors += 1
                            continue
                    
                    # Erfolg! Bild gefunden
                    keywords_count = len(data.get('keywords', []))
                    title = data.get('title', 'Unbekannt')
                    
                    print(f"   ✅ GEFUNDEN: {keywords_count} Keywords")
                    print(f"   📋 Titel: {title[:50]}...")
                    
                    if data.get('keywords'):
                        print(f"   🏷️ Sample: {', '.join(data['keywords'][:6])}...")
                    
                    # Zur Datenbank hinzufügen
                    image_data = {
                        'id': f"id_scraper_{current_id}",
                        'title': title,
                        'description': data.get('description', ''),
                        'url': url,
                        'thumb_url': data.get('thumb_url', ''),
                        'keywords': data.get('keywords', []),
                        'category': f'id_scraped_{pattern.split("/")[-2]}'
                    }
                    
                    self.db.add_image_with_tags(image_data)
                    scraped_count += 1
                    consecutive_404s = 0  # Reset bei Erfolg
                    scraped_this_id = True
                    
                    print(f"   💾 ✅ Bild #{scraped_count} zur DB hinzugefügt")
                    
                    # Fortschritt alle 25 Bilder
                    if scraped_count % 25 == 0:
                        stats = self.db.get_tag_statistics()
                        print(f"\n📊 ZWISCHENSTAND nach {scraped_count} Bildern:")
                        print(f"   🖼️ Gesamt Bilder: {stats['total_images']}")
                        print(f"   🏷️ Gesamt Tags: {stats['total_tags']}")
                        print(f"   🔤 Einzigartige Tags: {stats['unique_tags']}")
                        print(f"   📈 Ø Tags/Bild: {stats['total_tags']/stats['total_images']:.1f}")
                    
                    break
                    
                except KeyboardInterrupt:
                    print("\n⚠️ ID Scraping unterbrochen durch User")
                    return self._final_stats(scraped_count, total_errors, current_id)
                except Exception as e:
                    print(f"   ❌ Unerwarteter Fehler: {str(e)[:50]}...")
                    total_errors += 1
                    continue
            
            # Wenn kein Pattern funktioniert hat, ist die ID nicht vorhanden
            if not scraped_this_id:
                consecutive_404s += 1
                print(f"   💀 ID {current_id} nicht gefunden ({consecutive_404s}/{max_consecutive_404s} aufeinanderfolgende 404s)")
            
            # Nächste ID
            current_id += 1
            
            # Höfliche Pause (kürzer bei 404s)
            if scraped_this_id:
                pause = random.uniform(2, 4)
                print(f"   ⏸️ Pause: {pause:.1f}s...")
                time.sleep(pause)
            else:
                time.sleep(0.5)  # Kurze Pause bei 404
        
        return self._final_stats(scraped_count, total_errors, current_id)
    
    def _final_stats(self, scraped_count, total_errors, final_id):
        """Zeigt finale Statistiken"""
        print(f"\n🎉 ID SCRAPING ABGESCHLOSSEN!")
        print("=" * 50)
        print(f"✅ Bilder gescraped: {scraped_count}")
        print(f"❌ Fehler: {total_errors}")
        print(f"🆔 Finale ID: {final_id}")
        print(f"🔄 IDs getestet: {final_id - 1454800357}")  # Assuming we start from your example
        
        # Final DB Stats
        stats = self.db.get_tag_statistics()
        print(f"\n📊 FINALE DATENBANK:")
        print(f"   🖼️ Bilder: {stats['total_images']}")
        print(f"   🏷️ Tag-Zuordnungen: {stats['total_tags']}")
        print(f"   🔤 Einzigartige Tags: {stats['unique_tags']}")
        print(f"   📊 Ø Tags/Bild: {stats['total_tags']/stats['total_images']:.1f}")
        
        # Top Tags
        print(f"\n🏆 TOP 15 HÄUFIGSTE TAGS:")
        for i, (tag_name, freq) in enumerate(stats['top_tags'][:15], 1):
            print(f"   {i:2}. '{tag_name}' ({freq}x)")
        
        return {
            'scraped': scraped_count,
            'errors': total_errors,
            'final_id': final_id,
            'final_stats': stats
        }
    
    def find_good_start_id(self, test_range_start: int = 1454800000, test_count: int = 100):
        """Findet eine gute Start-ID mit vielen verfügbaren Bildern"""
        print(f"🔍 Suche gute Start-ID ab {test_range_start}...")
        
        found_ids = []
        
        for i in range(test_count):
            test_id = test_range_start + i * 1000  # Teste jede 1000. ID
            url = f"https://www.gettyimages.de/foto/{test_id}"
            
            try:
                data = self.scraper.scrape_image_details(url)
                if 'error' not in data:
                    found_ids.append(test_id)
                    print(f"   ✅ ID {test_id}: {data.get('title', 'Unbekannt')[:40]}...")
                    
                    if len(found_ids) >= 5:
                        break
                        
            except:
                continue
            
            if i % 10 == 0:
                print(f"   🔍 Getestet bis ID: {test_id}")
        
        if found_ids:
            good_start = min(found_ids)
            print(f"\n🎯 Empfohlene Start-ID: {good_start}")
            return good_start
        else:
            print(f"\n⚠️ Keine guten IDs gefunden, verwende: {test_range_start}")
            return test_range_start

def main():
    scraper = GettyIdScraper()
    
    # Deine Beispiel-ID als Start verwenden
    start_id = 1454800357
    
    # Optional: Gute Start-ID finden
    # start_id = scraper.find_good_start_id()
    
    # 1000 Bilder scrapen
    result = scraper.scrape_by_id_range(
        start_id=start_id,
        target_images=1000,
        max_consecutive_404s=100  # Mehr 404s tolerieren
    )
    
    print(f"\n🎊 Scraping fertig! Final result: {result}")

if __name__ == "__main__":
    main()