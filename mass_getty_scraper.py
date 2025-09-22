#!/usr/bin/env python3
"""
Mass Getty Scraper
Scrapt systematisch 1000+ Getty-Bilder durch keyword-basierte Suchen
"""

from getty_web_scraper import GettyWebScraper
from getty_scraper import GettyTagDatabase
import time
import random
import requests
from urllib.parse import quote
import re

class MassGettyScaper:
    def __init__(self):
        self.scraper = GettyWebScraper()
        self.db = GettyTagDatabase()
        self.scraped_urls = set()
        
    def search_getty_images_by_keyword(self, keyword, max_pages=5):
        """Sucht Getty-Bilder über Keyword und findet echte URLs"""
        found_urls = []
        
        search_patterns = [
            f"https://www.gettyimages.de/fotos/{quote(keyword)}",
            f"https://www.gettyimages.de/bilder/{quote(keyword)}",
            f"https://www.gettyimages.de/search/2/image?phrase={quote(keyword)}"
        ]
        
        for search_url in search_patterns:
            try:
                print(f"🔍 Suche nach '{keyword}' auf: {search_url[:60]}...")
                response = self.scraper.session.get(search_url, timeout=15)
                
                if response.status_code == 200:
                    # Getty Detail-URLs aus Suchergebnissen extrahieren
                    detail_urls = re.findall(r'href="(/detail/[^"]+)"', response.text)
                    
                    for detail_path in detail_urls[:20]:  # Max 20 pro Suchseite
                        full_url = f"https://www.gettyimages.de{detail_path}"
                        if full_url not in self.scraped_urls:
                            found_urls.append(full_url)
                    
                    print(f"   📸 {len(detail_urls[:20])} Bild-URLs gefunden")
                    
                    if found_urls:
                        break  # Bei Erfolg stoppen
                
                time.sleep(random.uniform(1, 3))  # Pause zwischen Suchseiten
                
            except Exception as e:
                print(f"   ⚠️ Search-Fehler: {e}")
                continue
        
        return found_urls[:50]  # Max 50 URLs pro Keyword
    
    def mass_scrape_getty(self, target_images=1000):
        """Scrapt massiv Getty-Bilder über verschiedene Keywords"""
        
        # Erweiterte Keyword-Liste für diverse Bilder
        keywords = [
            # Business & Professional
            "business meeting", "handshake", "office", "teamwork", "corporate", 
            "professional", "conference", "presentation", "success", "leadership",
            "strategy", "collaboration", "workplace", "executive", "networking",
            
            # Technology & Innovation
            "technology", "innovation", "artificial intelligence", "computer", 
            "smartphone", "digital", "internet", "coding", "startup", "data",
            "cloud computing", "cybersecurity", "robotics", "automation", "software",
            
            # Nature & Environment
            "landscape", "mountain", "forest", "ocean", "sunset", "wildlife",
            "environment", "nature", "scenic", "outdoor", "hiking", "adventure",
            "conservation", "climate", "sustainable", "green energy", "ecology",
            
            # People & Lifestyle
            "family", "portrait", "lifestyle", "happiness", "diversity", "friendship",
            "children", "elderly", "community", "celebration", "fitness", "health",
            "wellness", "meditation", "yoga", "sports", "recreation", "travel",
            
            # Creative & Arts
            "art", "creativity", "design", "photography", "music", "culture",
            "artistic", "abstract", "modern art", "classical", "performance",
            "museum", "gallery", "sculpture", "painting", "digital art",
            
            # Food & Cooking
            "food", "cooking", "restaurant", "chef", "healthy eating", "organic",
            "fresh", "ingredients", "cuisine", "kitchen", "dining", "nutrition",
            "farm", "harvest", "market", "bakery", "coffee", "wine",
            
            # Architecture & Urban
            "architecture", "building", "city", "urban", "skyscraper", "historic",
            "modern", "construction", "design", "residential", "commercial",
            "bridge", "landmark", "interior", "exterior", "street", "downtown",
            
            # Fashion & Beauty
            "fashion", "style", "beauty", "model", "elegant", "trendy", "clothing",
            "accessories", "jewelry", "cosmetics", "hair", "makeup", "luxury",
            
            # Transportation
            "car", "transportation", "travel", "airplane", "train", "boat",
            "electric vehicle", "public transport", "road", "traffic", "shipping",
            
            # Education & Science
            "education", "learning", "student", "teacher", "school", "university",
            "science", "research", "laboratory", "experiment", "discovery",
            "knowledge", "books", "library", "study", "graduation",
            
            # Healthcare & Medical
            "healthcare", "medical", "doctor", "hospital", "medicine", "patient",
            "treatment", "surgery", "pharmacy", "dental", "nursing", "therapy",
            
            # Finance & Economics
            "finance", "money", "banking", "investment", "economy", "market",
            "trading", "cryptocurrency", "stock", "business growth", "profit"
        ]
        
        print(f"🚀 Mass Getty Scraper")
        print("=" * 50)
        print(f"🎯 Ziel: {target_images} Bilder")
        print(f"🔤 Keywords: {len(keywords)}")
        print(f"📊 Startbasis: {self.db.get_tag_statistics()['total_images']} Bilder")
        
        total_scraped = 0
        total_errors = 0
        keyword_count = 0
        
        for keyword in keywords:
            if total_scraped >= target_images:
                break
                
            keyword_count += 1
            print(f"\n🔤 [{keyword_count}/{len(keywords)}] Keyword: '{keyword}'")
            print("=" * 60)
            
            try:
                # URLs für dieses Keyword finden
                urls = self.search_getty_images_by_keyword(keyword, max_pages=3)
                
                if not urls:
                    print(f"   ❌ Keine URLs für '{keyword}' gefunden")
                    continue
                
                print(f"   🎯 {len(urls)} URLs zum Scrapen gefunden")
                
                # Bilder für dieses Keyword scrapen
                keyword_scraped = 0
                for i, url in enumerate(urls, 1):
                    if total_scraped >= target_images:
                        break
                    
                    print(f"\n   📸 [{i}/{len(urls)}] Scraping: {url[:60]}...")
                    
                    try:
                        data = self.scraper.scrape_image_details(url)
                        
                        if 'error' in data:
                            print(f"   ❌ {data['error'][:50]}...")
                            total_errors += 1
                            continue
                        
                        # Erfolg!
                        keywords_found = len(data.get('keywords', []))
                        print(f"   ✅ {keywords_found} Keywords: {data.get('title', '')[:40]}...")
                        
                        # Zur Datenbank hinzufügen
                        image_data = {
                            'id': f"mass_{total_scraped+1}_{data.get('id', int(time.time()))}",
                            'title': data.get('title', 'Unbekannt'),
                            'description': data.get('description', ''),
                            'url': url,
                            'thumb_url': data.get('thumb_url', ''),
                            'keywords': data.get('keywords', []),
                            'category': f'mass_scraped_{keyword.replace(" ", "_")}'
                        }
                        
                        self.db.add_image_with_tags(image_data)
                        self.scraped_urls.add(url)
                        total_scraped += 1
                        keyword_scraped += 1
                        
                        # Fortschritt alle 50 Bilder
                        if total_scraped % 50 == 0:
                            stats = self.db.get_tag_statistics()
                            print(f"\n📊 ZWISCHENSTAND nach {total_scraped} Bildern:")
                            print(f"   🖼️ Bilder: {stats['total_images']}")
                            print(f"   🏷️ Tags: {stats['total_tags']}")
                            print(f"   🔤 Einzigartige Tags: {stats['unique_tags']}")
                        
                        # Höfliche Pause
                        pause = random.uniform(2, 4)
                        time.sleep(pause)
                        
                    except KeyboardInterrupt:
                        print("\n⚠️ Mass Scraping unterbrochen durch User")
                        return self._final_stats(total_scraped, total_errors)
                    except Exception as e:
                        print(f"   ❌ Fehler: {str(e)[:50]}...")
                        total_errors += 1
                        continue
                
                print(f"   📊 Keyword '{keyword}': {keyword_scraped} Bilder erfolgreich")
                
                # Pause zwischen Keywords
                time.sleep(random.uniform(3, 6))
                
            except Exception as e:
                print(f"   ❌ Keyword-Fehler: {e}")
                continue
        
        return self._final_stats(total_scraped, total_errors)
    
    def _final_stats(self, total_scraped, total_errors):
        """Zeigt finale Statistiken"""
        print(f"\n🎉 MASS SCRAPING ABGESCHLOSSEN!")
        print("=" * 60)
        print(f"✅ Bilder gescraped: {total_scraped}")
        print(f"❌ Fehler: {total_errors}")
        print(f"📈 Erfolgsrate: {(total_scraped/(total_scraped+total_errors)*100):.1f}%" if (total_scraped+total_errors) > 0 else "0%")
        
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
            'scraped': total_scraped,
            'errors': total_errors,
            'final_stats': stats
        }

def main():
    scraper = MassGettyScaper()
    result = scraper.mass_scrape_getty(target_images=1000)

if __name__ == "__main__":
    main()