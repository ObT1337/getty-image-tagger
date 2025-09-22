#!/usr/bin/env python3
"""
Bilingual Getty Keyword Hopping Scraper
Springt zwischen deutschen und englischen Getty Images Seiten und sammelt Keywords aus beiden Sprachen
"""

from bilingual_getty_scraper import BilingualGettyScraper
from getty_scraper import GettyTagDatabase
import time
import random
import re
from urllib.parse import urljoin, urlparse
import logging

# Setup Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BilingualKeywordHopper:
    def __init__(self):
        """Initialisiert den bilingualen Keyword Hopper"""
        self.bilingual_scraper = BilingualGettyScraper()
        self.db = GettyTagDatabase()
        self.visited_urls = set()
        self.scraped_images = []
        self.language_mappings = {}
        
        # Strategien für das Hopping zwischen den Sprachen
        self.hop_strategies = [
            'stay_same_language',      # Bleibe in derselben Sprache
            'switch_language',         # Wechsel zur anderen Sprache
            'bilingual_deep_dive',     # Scrape beide Sprachen des gleichen Bildes
        ]
        
        # Gewichtung der Strategien
        self.strategy_weights = [0.4, 0.3, 0.3]  # 40% stay, 30% switch, 30% bilingual
        
    def extract_keyword_links_bilingual(self, html_content, current_language='de'):
        """Extrahiert Keyword-Links aus beiden Sprachversionen"""
        keyword_links = {
            'de': [],
            'en': [],
            'neutral': []  # Links die für beide Sprachen funktionieren
        }
        
        try:
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Basis-URLs für beide Sprachen
            base_urls = {
                'de': 'https://www.gettyimages.de',
                'en': 'https://www.gettyimages.com'
            }
            
            # Standard Keyword-Selektoren
            keyword_selectors = [
                'a[href*="search"]',
                'a[href*="fotos/"]', 
                'a[href*="photos/"]',
                'a[href*="images/"]',
                'a[href*="bilder/"]',
                '.asset-keywords a',
                '.keywords a',
                '.tags a',
                'a[data-testid*="keyword"]',
                'a[href*="phrase="]'
            ]
            
            # Links extrahieren
            for selector in keyword_selectors:
                elements = soup.select(selector)
                for elem in elements[:15]:  # Max 15 pro Selector
                    href = elem.get('href', '')
                    keyword_text = elem.get_text().strip()
                    
                    if href and len(keyword_text) > 2:
                        # Bestimme Sprache des Links
                        if 'gettyimages.de' in href:
                            full_url = urljoin(base_urls['de'], href)
                            keyword_links['de'].append({
                                'url': full_url,
                                'keyword': keyword_text,
                                'language': 'de'
                            })
                        elif 'gettyimages.com' in href:
                            full_url = urljoin(base_urls['en'], href)
                            keyword_links['en'].append({
                                'url': full_url,
                                'keyword': keyword_text,
                                'language': 'en'
                            })
                        else:
                            # Relativer Link - für beide Sprachen erstellen
                            for lang, base_url in base_urls.items():
                                full_url = urljoin(base_url, href)
                                keyword_links[lang].append({
                                    'url': full_url,
                                    'keyword': keyword_text,
                                    'language': lang
                                })
            
            # Meta Keywords extrahieren und in beide Sprachen übersetzen
            meta_keywords = soup.find('meta', attrs={'name': 'keywords'})
            if meta_keywords:
                keywords_content = meta_keywords.get('content', '')
                keywords_list = [kw.strip().rstrip(',') for kw in keywords_content.split(',') if kw.strip()]
                
                for keyword in keywords_list[:12]:  # Max 12 Keywords
                    if len(keyword) > 3:
                        # Search-URLs für beide Sprachen erstellen
                        search_patterns = [
                            ('de', f"https://www.gettyimages.de/fotos/{keyword.replace(' ', '+')}"),
                            ('de', f"https://www.gettyimages.de/search/2/image?phrase={keyword.replace(' ', '+')}"),
                            ('en', f"https://www.gettyimages.com/photos/{keyword.replace(' ', '+')}"),
                            ('en', f"https://www.gettyimages.com/search/2/image?phrase={keyword.replace(' ', '+')}")
                        ]
                        
                        for lang, search_url in search_patterns:
                            if search_url not in self.visited_urls:
                                keyword_links[lang].append({
                                    'url': search_url,
                                    'keyword': keyword,
                                    'language': lang
                                })
                                break  # Nur ein Link pro Keyword und Sprache
            
            # Statistiken
            total_links = sum(len(links) for links in keyword_links.values())
            logger.info(f"🔗 {total_links} Keyword-Links gefunden:")
            logger.info(f"   🇩🇪 Deutsch: {len(keyword_links['de'])}")
            logger.info(f"   🇬🇧 Englisch: {len(keyword_links['en'])}")
            
        except Exception as e:
            logger.error(f"⚠️ Fehler beim Extrahieren der bilingualen Keyword-Links: {e}")
        
        return keyword_links
    
    def choose_next_hop_strategy(self):
        """Wählt die nächste Hopping-Strategie"""
        return random.choices(
            self.hop_strategies, 
            weights=self.strategy_weights, 
            k=1
        )[0]
    
    def find_random_image_from_search_bilingual(self, search_url, language):
        """Findet ein zufälliges Bild von einer Getty-Search-Seite (sprachspezifisch)"""
        try:
            self.bilingual_scraper.set_language_context(language)
            response = self.bilingual_scraper.session.get(search_url, timeout=15)
            
            if response.status_code != 200:
                return None
            
            # Sprachspezifische Bildlink-Pattern
            if language == 'de':
                image_patterns = [
                    r'href="(/detail/foto/[^"]+)"',
                    r'href="(/detail/illustration/[^"]+)"',
                    r'href="(/detail/vektor/[^"]+)"'
                ]
                base_url = "https://www.gettyimages.de"
            else:  # Englisch
                image_patterns = [
                    r'href="(/detail/photo/[^"]+)"',
                    r'href="(/detail/illustration/[^"]+)"',
                    r'href="(/detail/vector/[^"]+)"'
                ]
                base_url = "https://www.gettyimages.com"
            
            image_links = []
            for pattern in image_patterns:
                matches = re.findall(pattern, response.text)
                for match in matches:
                    full_url = urljoin(base_url, match)
                    if full_url not in self.visited_urls:
                        image_links.append(full_url)
            
            # Zufälliges Bild auswählen
            if image_links:
                return random.choice(image_links)
            
        except Exception as e:
            logger.error(f"⚠️ Fehler bei der bilingualen Bild-Suche: {e}")
        
        return None
    
    def hop_through_keywords_bilingual(self, start_url, max_images=50, max_hops=100):
        """Hauptfunktion: Springt durch Getty mit bilingualen Keyword-Verbindungen"""
        
        logger.info("🦘🌍 Bilingualer Getty Keyword Hopper")
        logger.info("=" * 50)
        logger.info(f"🎯 Ziel: {max_images} Bilder sammeln")
        logger.info(f"🌍 Beide Sprachen: Deutsch & Englisch")
        logger.info(f"🔗 Start: {start_url[:60]}...")
        
        current_url = start_url
        current_language = 'de' if 'gettyimages.de' in start_url else 'en'
        hop_count = 0
        scraped_count = 0
        
        while scraped_count < max_images and hop_count < max_hops:
            hop_count += 1
            
            logger.info(f"\n🦘 Hop #{hop_count} - Scraped: {scraped_count}/{max_images}")
            logger.info(f"🌍 Aktuelle Sprache: {'🇩🇪 Deutsch' if current_language == 'de' else '🇬🇧 Englisch'}")
            logger.info("=" * 80)
            
            if current_url in self.visited_urls:
                logger.info("⚠️ URL bereits besucht, überspringe...")
                continue
            
            self.visited_urls.add(current_url)
            logger.info(f"🔍 Aktuell: {current_url[:70]}...")
            
            try:
                # Wähle Hopping-Strategie
                strategy = self.choose_next_hop_strategy()
                logger.info(f"🎲 Strategie: {strategy}")
                
                # Prüfen ob es eine Bildseite oder Suchseite ist
                if '/detail/' in current_url:
                    # Es ist eine Bildseite - scrapen basierend auf Strategie
                    if strategy == 'bilingual_deep_dive':
                        logger.info("🌍 Bilingual Deep Dive - scrape beide Sprachen...")
                        bilingual_data = self.bilingual_scraper.scrape_image_bilingual(current_url)
                        
                        if 'error' not in bilingual_data and bilingual_data['de']['keywords']:
                            # Bilingual erfolgreich gescraped
                            de_keywords = bilingual_data['de']['keywords']
                            en_keywords = bilingual_data['en']['keywords']
                            
                            logger.info(f"✅ Bilingual Titel: {bilingual_data['de']['title'][:40]}...")
                            logger.info(f"🇩🇪 Deutsche Keywords: {len(de_keywords)}")
                            logger.info(f"🇬🇧 Englische Keywords: {len(en_keywords)}")
                            
                            # Beide Versionen zur Datenbank hinzufügen
                            self._save_bilingual_image_data(bilingual_data, hop_count)
                            
                            # Language mappings sammeln
                            self.language_mappings.update(bilingual_data.get('language_mapping', {}))
                            
                            scraped_count += 1
                            logger.info(f"💾 ✅ Bilingual Bild #{scraped_count} zur Datenbank hinzugefügt")
                            
                            # Keyword-Links für nächsten Hop finden
                            response = self.bilingual_scraper.session.get(current_url, timeout=15)
                            keyword_links = self.extract_keyword_links_bilingual(response.text, current_language)
                            
                            # Nächste Sprache und URL wählen
                            next_language = random.choice(['de', 'en'])
                            available_links = keyword_links[next_language]
                            
                            if available_links:
                                next_link = random.choice(available_links)
                                current_url = next_link['url']
                                current_language = next_language
                                logger.info(f"🎯 Nächster Hop ({current_language}): {current_url[:60]}...")
                            else:
                                logger.info("⚠️ Keine bilingualen Keyword-Links gefunden")
                                break
                        else:
                            logger.error(f"❌ Bilingual Scraping fehlgeschlagen: {bilingual_data.get('error', 'Unbekannt')}")
                            break
                    
                    else:
                        # Standard single-language scraping
                        logger.info(f"📸 Single Language Scrape ({current_language})...")
                        single_data = self.bilingual_scraper._scrape_single_language(current_url, current_language)
                        
                        if 'error' not in single_data and single_data.get('keywords'):
                            logger.info(f"✅ Titel: {single_data['title'][:50]}...")
                            logger.info(f"🏷️ Keywords: {len(single_data['keywords'])} gefunden")
                            
                            # Zur Datenbank hinzufügen
                            self._save_single_image_data(single_data, hop_count, current_language)
                            scraped_count += 1
                            
                            logger.info(f"💾 ✅ Bild #{scraped_count} zur Datenbank hinzugefügt")
                            logger.info(f"📋 Sample Keywords: {', '.join(single_data['keywords'][:8])}...")
                            
                            # Keyword-Links für nächsten Hop finden
                            response = self.bilingual_scraper.session.get(current_url, timeout=15)
                            keyword_links = self.extract_keyword_links_bilingual(response.text, current_language)
                            
                            # Strategie für nächsten Hop
                            if strategy == 'switch_language':
                                next_language = 'en' if current_language == 'de' else 'de'
                                logger.info(f"🔄 Wechsel zu {next_language}")
                            else:  # stay_same_language
                                next_language = current_language
                                logger.info(f"↔️ Bleibe bei {current_language}")
                            
                            available_links = keyword_links[next_language]
                            
                            if available_links:
                                next_link = random.choice(available_links)
                                current_url = next_link['url']
                                current_language = next_language
                                logger.info(f"🎯 Nächster Hop: {current_url[:60]}...")
                            else:
                                # Fallback zur anderen Sprache
                                fallback_language = 'en' if next_language == 'de' else 'de'
                                fallback_links = keyword_links[fallback_language]
                                
                                if fallback_links:
                                    next_link = random.choice(fallback_links)
                                    current_url = next_link['url']
                                    current_language = fallback_language
                                    logger.info(f"🔄 Fallback zu {current_language}: {current_url[:60]}...")
                                else:
                                    logger.info("⚠️ Keine Keyword-Links in beiden Sprachen gefunden")
                                    break
                        else:
                            logger.error(f"❌ Scraping fehlgeschlagen: {single_data.get('error', 'Unbekannt')}")
                            break
                
                elif '/search/' in current_url or '/fotos/' in current_url or '/photos/' in current_url:
                    # Es ist eine Suchseite - zufälliges Bild finden
                    logger.info(f"🔍 Suche zufälliges Bild auf {current_language} Suchseite...")
                    next_image = self.find_random_image_from_search_bilingual(current_url, current_language)
                    
                    if next_image:
                        logger.info(f"🎲 Zufälliges Bild gefunden: {next_image[:60]}...")
                        current_url = next_image
                    else:
                        logger.info("❌ Kein Bild auf Suchseite gefunden")
                        break
                
                else:
                    logger.info("❓ Unbekannter URL-Typ, beende...")
                    break
                
                # Höfliche Pause
                pause = random.uniform(2, 5)
                logger.info(f"⏸️ Pause: {pause:.1f}s...")
                time.sleep(pause)
                
            except KeyboardInterrupt:
                logger.info("\n⚠️ Hopping unterbrochen durch User")
                break
            except Exception as e:
                logger.error(f"❌ Unerwarteter Fehler: {e}")
                
                # Versuche mit einem neuen zufälligen Keyword fortzufahren
                if self.scraped_images:
                    last_image = self.scraped_images[-1]
                    if last_image.get('keywords'):
                        random_keyword = random.choice(last_image['keywords'])
                        
                        # Zufällige Sprache wählen
                        current_language = random.choice(['de', 'en'])
                        base_url = 'https://www.gettyimages.de' if current_language == 'de' else 'https://www.gettyimages.com'
                        search_path = '/fotos/' if current_language == 'de' else '/photos/'
                        
                        current_url = f"{base_url}{search_path}{random_keyword.replace(' ', '+')}"
                        logger.info(f"🔄 Neustart mit Keyword ({current_language}): {random_keyword}")
                        continue
                break
        
        # Finale Statistiken
        self._print_bilingual_hop_statistics(hop_count, scraped_count)
    
    def _save_bilingual_image_data(self, bilingual_data, hop_count):
        """Speichert bilinguale Bilddaten"""
        try:
            # Deutsche Version
            if bilingual_data['de']['keywords']:
                de_image_data = {
                    'id': f"hop_de_{hop_count}_{int(time.time())}",
                    'title': bilingual_data['de']['title'],
                    'description': bilingual_data['de']['description'],
                    'url': bilingual_data['de']['url'],
                    'thumb_url': '',
                    'keywords': bilingual_data['de']['keywords'],
                    'category': 'bilingual_hop_de'
                }
                self.db.add_image_with_tags(de_image_data)
                self.scraped_images.append(de_image_data)
            
            # Englische Version
            if bilingual_data['en']['keywords']:
                en_image_data = {
                    'id': f"hop_en_{hop_count}_{int(time.time())}",
                    'title': bilingual_data['en']['title'],
                    'description': bilingual_data['en']['description'],
                    'url': bilingual_data['en']['url'],
                    'thumb_url': '',
                    'keywords': bilingual_data['en']['keywords'],
                    'category': 'bilingual_hop_en'
                }
                self.db.add_image_with_tags(en_image_data)
                self.scraped_images.append(en_image_data)
                
        except Exception as e:
            logger.error(f"❌ Fehler beim Speichern der bilingualen Daten: {e}")
    
    def _save_single_image_data(self, image_data, hop_count, language):
        """Speichert einzelne Sprachversion"""
        try:
            db_image_data = {
                'id': f"hop_{language}_{hop_count}_{int(time.time())}",
                'title': image_data['title'],
                'description': image_data['description'],
                'url': image_data['url'],
                'thumb_url': '',
                'keywords': image_data['keywords'],
                'category': f'hop_{language}'
            }
            self.db.add_image_with_tags(db_image_data)
            self.scraped_images.append(db_image_data)
            
        except Exception as e:
            logger.error(f"❌ Fehler beim Speichern der {language} Daten: {e}")
    
    def _print_bilingual_hop_statistics(self, hop_count, scraped_count):
        """Druckt finale bilinguale Hopping-Statistiken"""
        logger.info(f"\n🎉🌍 Bilinguales Keyword Hopping abgeschlossen!")
        logger.info("=" * 70)
        logger.info(f"🦘 Hops durchgeführt: {hop_count}")
        logger.info(f"✅ Bilder gescraped: {scraped_count}")
        logger.info(f"🔗 URLs besucht: {len(self.visited_urls)}")
        logger.info(f"🌐 Sprach-Mappings gesammelt: {len(self.language_mappings)}")
        
        if self.scraped_images:
            # Sprachverteilung
            de_images = [img for img in self.scraped_images if 'de' in img.get('category', '')]
            en_images = [img for img in self.scraped_images if 'en' in img.get('category', '')]
            
            logger.info(f"🇩🇪 Deutsche Bilder: {len(de_images)}")
            logger.info(f"🇬🇧 Englische Bilder: {len(en_images)}")
            
            total_keywords = sum(len(img['keywords']) for img in self.scraped_images)
            avg_keywords = total_keywords / len(self.scraped_images)
            logger.info(f"🏷️ Gesamt Keywords gesammelt: {total_keywords}")
            logger.info(f"📊 Durchschnitt Keywords pro Bild: {avg_keywords:.1f}")
            
            # Sample der gesammelten Bilder
            logger.info(f"\n📸 Sample der gesammelten Bilder:")
            for i, img in enumerate(self.scraped_images[:8], 1):
                lang_flag = "🇩🇪" if 'de' in img.get('category', '') else "🇬🇧"
                logger.info(f"   {i}. {lang_flag} {img['title'][:35]}... ({len(img['keywords'])} Keywords)")
        
        # Language mappings
        if self.language_mappings:
            logger.info(f"\n🌐 Beispiel Sprach-Mappings:")
            for i, (de, en) in enumerate(list(self.language_mappings.items())[:8], 1):
                logger.info(f"   {i}. {de} → {en}")
        
        # Datenbank-Statistiken updaten
        try:
            stats = self.db.get_tag_statistics()
            logger.info(f"\n📊 Aktuelle Datenbank:")
            logger.info(f"   🖼️ Bilder: {stats['total_images']}")
            logger.info(f"   🏷️ Tags: {stats['total_tags']}")
            logger.info(f"   🔤 Einzigartige Tags: {stats['unique_tags']}")
        except:
            pass


def main():
    """Hauptfunktion für bilinguales Keyword Hopping"""
    import sys
    
    # Standardmäßig mit einem bekannten funktionierenden Bild starten
    start_urls = [
        "https://www.gettyimages.de/detail/illustration/otherworldly-landscape-lizenfreie-illustration/2230951777",
        "https://www.gettyimages.com/detail/photo/business-meeting-royalty-free-image/1157729748"
    ]
    
    if len(sys.argv) > 1:
        start_url = sys.argv[1]
    else:
        start_url = random.choice(start_urls)
        logger.info(f"🎲 Zufällige Start-URL gewählt: {start_url}")
    
    if len(sys.argv) > 2:
        max_images = int(sys.argv[2])
    else:
        max_images = 40  # Standardmäßig 40 Bilder sammeln (mehr wegen bilingual)
    
    hopper = BilingualKeywordHopper()
    hopper.hop_through_keywords_bilingual(start_url, max_images=max_images)


if __name__ == "__main__":
    main()