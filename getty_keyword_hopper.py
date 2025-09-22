#!/usr/bin/env python3
"""
Getty Keyword Hopping Scraper
Folgt Keyword-Links von einem Getty-Bild zum nächsten und sammelt so organisch verwandte Bilder
"""

from getty_web_scraper import GettyWebScraper
from getty_scraper import GettyTagDatabase
import time
import random
import re
from urllib.parse import urljoin, urlparse

class GettyKeywordHopper:
    def __init__(self):
        self.scraper = GettyWebScraper()
        self.db = GettyTagDatabase()
        self.visited_urls = set()
        self.scraped_images = []
        
    def extract_keyword_links(self, html_content):
        """Extrahiert Keyword-Links aus der Getty-Bildseite"""
        keyword_links = []
        
        try:
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Methode 1: Direkte Keyword/Tag Links finden
            keyword_selectors = [
                'a[href*="search"]',
                'a[href*="fotos/"]', 
                'a[href*="images/"]',
                '.asset-keywords a',
                '.keywords a',
                '.tags a',
                'a[data-testid*="keyword"]',
                'a[href*="phrase="]'
            ]
            
            base_url = "https://www.gettyimages.de"
            
            for selector in keyword_selectors:
                elements = soup.select(selector)
                for elem in elements[:10]:  # Max 10 per selector
                    href = elem.get('href', '')
                    if href:
                        full_url = urljoin(base_url, href)
                        if full_url not in self.visited_urls and 'gettyimages.de' in full_url:
                            keyword_links.append(full_url)
            
            # Methode 2: Keywords direkt aus HTML extrahieren für Search-URLs
            # Nach Meta Keywords suchen
            meta_keywords = soup.find('meta', attrs={'name': 'keywords'})
            if meta_keywords:
                keywords_content = meta_keywords.get('content', '')
                keywords_list = [kw.strip().rstrip(',') for kw in keywords_content.split(',') if kw.strip()]
                
                for keyword in keywords_list[:10]:  # Max 10 Keywords
                    if len(keyword) > 3:  # Nur längere Keywords
                        # Verschiedene Search-URL-Formate versuchen
                        search_patterns = [
                            f"https://www.gettyimages.de/fotos/{keyword.replace(' ', '+')}",
                            f"https://www.gettyimages.de/search/2/image?phrase={keyword.replace(' ', '+')}"
                        ]
                        
                        for search_url in search_patterns:
                            if search_url not in self.visited_urls:
                                keyword_links.append(search_url)
                                break  # Nur eines pro Keyword
            
            # Methode 3: Ähnliche Bilder Links
            similar_selectors = [
                'a[href*="detail/"]',
                '.similar-images a',
                '.related-images a'
            ]
            
            for selector in similar_selectors:
                elements = soup.select(selector)
                for elem in elements[:5]:  # Max 5 ähnliche Bilder
                    href = elem.get('href', '')
                    if href and '/detail/' in href:
                        full_url = urljoin(base_url, href)
                        if full_url not in self.visited_urls:
                            keyword_links.append(full_url)
            
        except Exception as e:
            print(f"⚠️ Fehler beim Extrahieren der Keyword-Links: {e}")
        
        # Duplikate entfernen und mischen
        unique_links = list(set(keyword_links))
        random.shuffle(unique_links)
        
        print(f"🔗 {len(unique_links)} Keyword-Links gefunden")
        return unique_links[:25]  # Max 25 Links zurückgeben
    
    def find_random_image_from_search(self, search_url):
        """Findet ein zufälliges Bild von einer Getty-Search-Seite"""
        try:
            response = self.scraper.session.get(search_url, timeout=15)
            if response.status_code != 200:
                return None
            
            # Bildlinks aus Suchergebnissen extrahieren
            image_patterns = [
                r'href="(/detail/foto/[^"]+)"',
                r'href="(/detail/illustration/[^"]+)"',
                r'href="(/detail/vektor/[^"]+)"'
            ]
            
            image_links = []
            for pattern in image_patterns:
                matches = re.findall(pattern, response.text)
                for match in matches:
                    full_url = urljoin("https://www.gettyimages.de", match)
                    if full_url not in self.visited_urls:
                        image_links.append(full_url)
            
            # Zufälliges Bild auswählen
            if image_links:
                return random.choice(image_links)
            
        except Exception as e:
            print(f"⚠️ Fehler bei der Bild-Suche: {e}")
        
        return None
    
    def hop_through_keywords(self, start_url, max_images=50, max_hops=100):
        """Hauptfunktion: Springt durch Getty über Keyword-Verbindungen"""
        
        print("🦘 Getty Keyword Hopper")
        print("=" * 40)
        print(f"🎯 Ziel: {max_images} Bilder sammeln")
        print(f"🔗 Start: {start_url[:60]}...")
        
        current_url = start_url
        hop_count = 0
        scraped_count = 0
        
        while scraped_count < max_images and hop_count < max_hops:
            hop_count += 1
            
            print(f"\n🦘 Hop #{hop_count} - Scraped: {scraped_count}/{max_images}")
            print("=" * 60)
            
            if current_url in self.visited_urls:
                print("⚠️ URL bereits besucht, überspringe...")
                continue
            
            self.visited_urls.add(current_url)
            print(f"🔍 Aktuell: {current_url[:70]}...")
            
            try:
                # Prüfen ob es eine Bildseite oder Suchseite ist
                if '/detail/' in current_url:
                    # Es ist eine Bildseite - scrapen
                    print("📸 Scrape Bildseite...")
                    data = self.scraper.scrape_image_details(current_url)
                    
                    if 'error' not in data and data.get('keywords'):
                        # Erfolgreich gescraped
                        print(f"✅ Titel: {data['title'][:50]}...")
                        print(f"🏷️ Keywords: {len(data['keywords'])} gefunden")
                        
                        # Mehr Keywords extrahieren (nicht nur die ersten 20)
                        if len(data['keywords']) > 20:
                            print(f"🎯 Verwende alle {len(data['keywords'])} Keywords")
                        
                        # Zur Datenbank hinzufügen
                        image_data = {
                            'id': f"hopper_{hop_count}_{data.get('id', int(time.time()))}",
                            'title': data['title'],
                            'description': data.get('description', ''),
                            'url': data['url'],
                            'thumb_url': data.get('thumb_url', ''),
                            'keywords': data['keywords'],  # Alle Keywords verwenden
                            'category': 'keyword_hopped'
                        }
                        
                        self.db.add_image_with_tags(image_data)
                        self.scraped_images.append(image_data)
                        scraped_count += 1
                        
                        print(f"💾 ✅ Bild #{scraped_count} zur Datenbank hinzugefügt")
                        print(f"📋 Sample Keywords: {', '.join(data['keywords'][:8])}...")
                        
                        # Keyword-Links für nächsten Hop finden
                        response = self.scraper.session.get(current_url, timeout=15)
                        keyword_links = self.extract_keyword_links(response.text)
                        
                        if keyword_links:
                            # Zufälligen Keyword-Link für nächsten Hop wählen
                            next_url = random.choice(keyword_links)
                            print(f"🎯 Nächster Hop: {next_url[:60]}...")
                            current_url = next_url
                        else:
                            print("⚠️ Keine Keyword-Links gefunden")
                            break
                    
                    else:
                        print(f"❌ Scraping fehlgeschlagen: {data.get('error', 'Unbekannt')}")
                        break
                
                elif '/search/' in current_url or '/fotos/' in current_url:
                    # Es ist eine Suchseite - zufälliges Bild finden
                    print("🔍 Suche zufälliges Bild auf Suchseite...")
                    next_image = self.find_random_image_from_search(current_url)
                    
                    if next_image:
                        print(f"🎲 Zufälliges Bild gefunden: {next_image[:60]}...")
                        current_url = next_image
                    else:
                        print("❌ Kein Bild auf Suchseite gefunden")
                        break
                
                else:
                    print("❓ Unbekannter URL-Typ, beende...")
                    break
                
                # Höfliche Pause
                pause = random.uniform(2, 5)
                print(f"⏸️ Pause: {pause:.1f}s...")
                time.sleep(pause)
                
            except KeyboardInterrupt:
                print("\n⚠️ Hopping unterbrochen durch User")
                break
            except Exception as e:
                print(f"❌ Unerwarteter Fehler: {e}")
                # Versuche mit einem neuen zufälligen Keyword fortzufahren
                if self.scraped_images:
                    last_image = self.scraped_images[-1]
                    if last_image['keywords']:
                        random_keyword = random.choice(last_image['keywords'])
                        current_url = f"https://www.gettyimages.de/fotos/{random_keyword.replace(' ', '+')}"
                        print(f"🔄 Neustart mit Keyword: {random_keyword}")
                        continue
                break
        
        # Finale Statistiken
        print(f"\n🎉 Keyword Hopping abgeschlossen!")
        print("=" * 50)
        print(f"🦘 Hops durchgeführt: {hop_count}")
        print(f"✅ Bilder gescraped: {scraped_count}")
        print(f"🔗 URLs besucht: {len(self.visited_urls)}")
        
        if self.scraped_images:
            total_keywords = sum(len(img['keywords']) for img in self.scraped_images)
            avg_keywords = total_keywords / len(self.scraped_images)
            print(f"🏷️ Gesamt Keywords gesammelt: {total_keywords}")
            print(f"📊 Durchschnitt Keywords pro Bild: {avg_keywords:.1f}")
            
            # Sample der gesammelten Bilder
            print(f"\n📸 Sample der gesammelten Bilder:")
            for i, img in enumerate(self.scraped_images[:5], 1):
                print(f"   {i}. {img['title'][:40]}... ({len(img['keywords'])} Keywords)")
        
        # Datenbank-Statistiken updaten
        stats = self.db.get_tag_statistics()
        print(f"\n📊 Aktuelle Datenbank:")
        print(f"   🖼️ Bilder: {stats['total_images']}")
        print(f"   🏷️ Tags: {stats['total_tags']}")
        print(f"   🔤 Einzigartige Tags: {stats['unique_tags']}")


def main():
    """Hauptfunktion"""
    import sys
    
    # Standardmäßig mit dem bekannten funktionierenden Bild starten
    start_url = "https://www.gettyimages.de/detail/illustration/otherworldly-landscape-lizenfreie-illustration/2230951777"
    
    if len(sys.argv) > 1:
        start_url = sys.argv[1]
    
    if len(sys.argv) > 2:
        max_images = int(sys.argv[2])
    else:
        max_images = 30  # Standardmäßig 30 Bilder sammeln
    
    hopper = GettyKeywordHopper()
    hopper.hop_through_keywords(start_url, max_images=max_images)


if __name__ == "__main__":
    main()