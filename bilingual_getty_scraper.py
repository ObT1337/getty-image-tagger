#!/usr/bin/env python3
"""
Bilingual Getty Images Keyword Scraper
Sammelt Keywords sowohl von der deutschen als auch der englischen Getty Images Seite
"""

import requests
from bs4 import BeautifulSoup
import json
import re
import time
import random
from typing import Dict, List, Optional, Tuple
from urllib.parse import urljoin, urlparse, parse_qs
import logging
from getty_web_scraper import GettyWebScraper
from getty_scraper import GettyTagDatabase

# Setup Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BilingualGettyScraper:
    def __init__(self):
        """Initialisiert den bilingualen Getty Scraper"""
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })
        
        # Sprachspezifische Konfiguration
        self.locales = {
            'de': {
                'base_url': 'https://www.gettyimages.de',
                'language_header': 'de-DE,de;q=0.9,en;q=0.8',
                'search_patterns': [
                    '/fotos/{keyword}',
                    '/search/2/image?phrase={keyword}',
                    '/bilder/{keyword}'
                ]
            },
            'en': {
                'base_url': 'https://www.gettyimages.com',
                'language_header': 'en-US,en;q=0.9',
                'search_patterns': [
                    '/photos/{keyword}',
                    '/search/2/image?phrase={keyword}',
                    '/images/{keyword}'
                ]
            }
        }
        
        self.db = GettyTagDatabase()
        self.scraped_data = {
            'de': [],  # Deutsche Keywords
            'en': [],  # Englische Keywords  
            'combined': []  # Kombinierte Bilder mit beiden Sprachversionen
        }
        
    def set_language_context(self, language: str):
        """Setzt die Sprachkonfiguration für Requests"""
        if language in self.locales:
            self.session.headers['Accept-Language'] = self.locales[language]['language_header']
            
    def convert_url_between_locales(self, url: str, target_language: str) -> Optional[str]:
        """Konvertiert eine Getty URL zwischen deutscher und englischer Version"""
        try:
            # Extrahiere die Bild-ID aus der URL
            image_id_match = re.search(r'/(\d+)/?$', url)
            if not image_id_match:
                return None
                
            image_id = image_id_match.group(1)
            
            # Extrahiere den Bildnamen (falls vorhanden)
            name_match = re.search(r'/([^/]+)-\d+/?$', url)
            image_name = name_match.group(1) if name_match else 'image'
            
            # Bestimme den Bildtyp aus der ursprünglichen URL
            image_type = 'foto'  # Standard
            if '/illustration/' in url:
                image_type = 'illustration'
            elif '/vektor/' in url:
                image_type = 'illustration'  # Englisch verwendet 'illustration' für Vektoren
            elif '/photo/' in url:
                image_type = 'photo'
                
            # URL für Zielsprache erstellen
            base_url = self.locales[target_language]['base_url']
            
            if target_language == 'en':
                if image_type == 'foto':
                    image_type = 'photo'
                new_url = f"{base_url}/detail/{image_type}/{image_name}/{image_id}"
            else:  # Deutsch
                if image_type == 'photo':
                    image_type = 'foto'
                new_url = f"{base_url}/detail/{image_type}/{image_name}/{image_id}"
                
            return new_url
            
        except Exception as e:
            logger.error(f"Fehler bei URL-Konvertierung: {e}")
            return None
    
    def scrape_image_bilingual(self, url: str) -> Dict:
        """Scraped ein Bild sowohl auf Deutsch als auch auf Englisch"""
        results = {
            'original_url': url,
            'de': {'url': url, 'keywords': [], 'title': '', 'description': ''},
            'en': {'url': '', 'keywords': [], 'title': '', 'description': ''},
            'combined_keywords': set(),
            'language_mapping': {}  # Deutsche -> Englische Keywords
        }
        
        try:
            # Bestimme die ursprüngliche Sprache
            original_language = 'de' if 'gettyimages.de' in url else 'en'
            other_language = 'en' if original_language == 'de' else 'de'
            
            logger.info(f"🌍 Scraping bilingual: {url}")
            
            # 1. Ursprüngliche Sprache scrapen
            self.set_language_context(original_language)
            time.sleep(random.uniform(1, 2))
            
            original_data = self._scrape_single_language(url, original_language)
            results[original_language] = original_data
            
            # 2. URL für andere Sprache konvertieren
            other_url = self.convert_url_between_locales(url, other_language)
            
            if other_url:
                results[other_language]['url'] = other_url
                
                # 3. Andere Sprache scrapen
                self.set_language_context(other_language)
                time.sleep(random.uniform(1, 2))
                
                other_data = self._scrape_single_language(other_url, other_language)
                results[other_language] = other_data
                
                # 4. Keywords kombinieren und Mapping erstellen
                de_keywords = set(results['de']['keywords'])
                en_keywords = set(results['en']['keywords'])
                
                results['combined_keywords'] = de_keywords.union(en_keywords)
                
                # Einfaches Mapping basierend auf Position (nicht perfekt, aber hilfreich)
                if len(results['de']['keywords']) > 0 and len(results['en']['keywords']) > 0:
                    min_length = min(len(results['de']['keywords']), len(results['en']['keywords']))
                    for i in range(min_length):
                        de_kw = results['de']['keywords'][i]
                        en_kw = results['en']['keywords'][i]
                        results['language_mapping'][de_kw] = en_kw
                
                logger.info(f"✅ Bilingual scraping erfolgreich:")
                logger.info(f"   🇩🇪 Deutsche Keywords: {len(results['de']['keywords'])}")
                logger.info(f"   🇬🇧 Englische Keywords: {len(results['en']['keywords'])}")
                logger.info(f"   🌍 Gesamt Keywords: {len(results['combined_keywords'])}")
                
            else:
                logger.warning(f"⚠️ Konnte URL nicht für {other_language} konvertieren")
                
        except Exception as e:
            logger.error(f"❌ Bilingual scraping Fehler: {e}")
            results['error'] = str(e)
            
        return results
    
    def _scrape_single_language(self, url: str, language: str) -> Dict:
        """Scraped ein einzelnes Bild in einer Sprache"""
        try:
            response = self.session.get(url, timeout=15)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            return {
                'url': url,
                'title': self._extract_title(soup),
                'description': self._extract_description(soup),
                'keywords': self._extract_keywords(soup, language),
                'language': language
            }
            
        except Exception as e:
            logger.error(f"❌ Single language scraping Fehler für {language}: {e}")
            return {
                'url': url,
                'title': '',
                'description': '',
                'keywords': [],
                'language': language,
                'error': str(e)
            }
    
    def _extract_title(self, soup: BeautifulSoup) -> str:
        """Extrahiert Bildtitel (sprachunabhängig)"""
        selectors = [
            'h1[data-testid="asset-title"]',
            'h1.asset-title',
            'h1.AssetTitle',
            '.asset-detail-title h1',
            'h1'
        ]
        
        for selector in selectors:
            element = soup.select_one(selector)
            if element:
                return element.get_text().strip()
        
        # Fallback: Page Title
        title_tag = soup.find('title')
        if title_tag:
            title = title_tag.get_text().strip()
            title = re.sub(r'\s*-\s*Getty Images.*$', '', title)
            return title
        
        return 'Unbekannter Titel'
    
    def _extract_description(self, soup: BeautifulSoup) -> str:
        """Extrahiert Bildbeschreibung (sprachunabhängig)"""
        selectors = [
            '[data-testid="asset-caption"]',
            '.asset-caption',
            '.AssetCaption',
            '.asset-detail-caption',
            'meta[name="description"]'
        ]
        
        for selector in selectors:
            if selector.startswith('meta'):
                element = soup.select_one(selector)
                if element:
                    return element.get('content', '').strip()
            else:
                element = soup.select_one(selector)
                if element:
                    return element.get_text().strip()
        
        return ''
    
    def _extract_keywords(self, soup: BeautifulSoup, language: str) -> List[str]:
        """Extrahiert Keywords mit sprachspezifischer Filterung"""
        keywords = set()
        
        # Methode 1: JSON-LD Structured Data
        json_scripts = soup.find_all('script', type='application/ld+json')
        for script in json_scripts:
            try:
                data = json.loads(script.string)
                if isinstance(data, dict) and 'keywords' in data:
                    if isinstance(data['keywords'], list):
                        keywords.update(data['keywords'])
                    elif isinstance(data['keywords'], str):
                        keywords.update([kw.strip() for kw in data['keywords'].split(',')])
            except (json.JSONDecodeError, AttributeError):
                continue
        
        # Methode 2: Meta Keywords
        meta_keywords = soup.find('meta', attrs={'name': 'keywords'})
        if meta_keywords:
            content = meta_keywords.get('content', '')
            keywords.update([kw.strip() for kw in content.split(',') if kw.strip()])
        
        # Methode 3: Getty-spezifische Keyword-Container
        keyword_selectors = [
            '.asset-keywords a',
            '.keywords a',
            '.tags a',
            '[data-testid="keywords"] a',
            '.keyword-list a',
            '.tag-list a'
        ]
        
        for selector in keyword_selectors:
            elements = soup.select(selector)
            for elem in elements:
                keyword = elem.get_text().strip()
                if keyword:
                    keywords.add(keyword)
        
        # Sprachspezifische Filterung
        cleaned_keywords = []
        skip_words = self._get_skip_words(language)
        
        for keyword in keywords:
            if keyword and len(keyword) > 2:
                clean_keyword = keyword.rstrip(',').strip()
                if clean_keyword and clean_keyword.lower() not in skip_words:
                    cleaned_keywords.append(clean_keyword)
        
        return cleaned_keywords
    
    def _get_skip_words(self, language: str) -> set:
        """Gibt sprachspezifische Skip-Wörter zurück"""
        base_skip = {'getty', 'images', 'stock', 'photo', 'image', 'picture'}
        
        if language == 'de':
            return base_skip.union({
                'foto', 'lizenzfrei', 'illustration', 'vektor', 'bilder',
                'der', 'die', 'das', 'und', 'oder', 'mit', 'von', 'zu', 
                'im', 'am', 'auf', 'für', 'ein', 'eine', 'einer'
            })
        else:  # Englisch
            return base_skip.union({
                'royalty', 'free', 'illustration', 'vector', 'photos',
                'the', 'and', 'or', 'with', 'of', 'to', 'in', 'on', 
                'at', 'for', 'a', 'an', 'is', 'are'
            })
    
    def bulk_scrape_bilingual(self, urls: List[str], max_images: int = 50) -> Dict:
        """Scraped mehrere Bilder bilingual"""
        logger.info(f"🌍 Starte bilinguales Bulk-Scraping für {len(urls)} URLs")
        
        results = {
            'scraped_images': [],
            'failed_urls': [],
            'language_mappings': {},
            'statistics': {
                'total_processed': 0,
                'successful': 0,
                'failed': 0,
                'de_keywords_total': 0,
                'en_keywords_total': 0,
                'combined_keywords_total': 0
            }
        }
        
        for i, url in enumerate(urls[:max_images], 1):
            try:
                logger.info(f"📸 Scraping {i}/{min(len(urls), max_images)}: {url[:60]}...")
                
                bilingual_data = self.scrape_image_bilingual(url)
                
                if 'error' not in bilingual_data:
                    # Erfolgreich gescraped
                    results['scraped_images'].append(bilingual_data)
                    
                    # Statistiken aktualisieren
                    stats = results['statistics']
                    stats['successful'] += 1
                    stats['de_keywords_total'] += len(bilingual_data['de']['keywords'])
                    stats['en_keywords_total'] += len(bilingual_data['en']['keywords'])
                    stats['combined_keywords_total'] += len(bilingual_data['combined_keywords'])
                    
                    # Language mappings sammeln
                    results['language_mappings'].update(bilingual_data.get('language_mapping', {}))
                    
                    # Zur Datenbank hinzufügen
                    self._save_bilingual_data_to_db(bilingual_data)
                    
                else:
                    results['failed_urls'].append(url)
                    results['statistics']['failed'] += 1
                
                results['statistics']['total_processed'] += 1
                
                # Höfliche Pause
                if i < len(urls):
                    pause = random.uniform(2, 4)
                    logger.info(f"⏸️ Pause: {pause:.1f}s...")
                    time.sleep(pause)
                
            except KeyboardInterrupt:
                logger.info("⚠️ Scraping unterbrochen durch User")
                break
            except Exception as e:
                logger.error(f"❌ Unerwarteter Fehler bei {url}: {e}")
                results['failed_urls'].append(url)
                results['statistics']['failed'] += 1
        
        # Finale Statistiken
        self._print_bilingual_statistics(results)
        
        return results
    
    def _save_bilingual_data_to_db(self, bilingual_data: Dict):
        """Speichert bilinguale Daten in der Datenbank"""
        try:
            # Deutsche Version speichern
            if bilingual_data['de']['keywords']:
                de_image_data = {
                    'id': f"de_{int(time.time() * 1000)}",
                    'title': bilingual_data['de']['title'],
                    'description': bilingual_data['de']['description'],
                    'url': bilingual_data['de']['url'],
                    'thumb_url': '',
                    'keywords': bilingual_data['de']['keywords'],
                    'category': 'bilingual_de'
                }
                self.db.add_image_with_tags(de_image_data)
            
            # Englische Version speichern
            if bilingual_data['en']['keywords']:
                en_image_data = {
                    'id': f"en_{int(time.time() * 1000)}",
                    'title': bilingual_data['en']['title'],
                    'description': bilingual_data['en']['description'],
                    'url': bilingual_data['en']['url'],
                    'thumb_url': '',
                    'keywords': bilingual_data['en']['keywords'],
                    'category': 'bilingual_en'
                }
                self.db.add_image_with_tags(en_image_data)
            
        except Exception as e:
            logger.error(f"❌ Fehler beim Speichern in DB: {e}")
    
    def _print_bilingual_statistics(self, results: Dict):
        """Druckt detaillierte bilinguale Statistiken"""
        stats = results['statistics']
        
        print(f"\n🌍 Bilinguales Scraping abgeschlossen!")
        print("=" * 60)
        print(f"📊 Verarbeitete Images: {stats['total_processed']}")
        print(f"✅ Erfolgreich: {stats['successful']}")
        print(f"❌ Fehlgeschlagen: {stats['failed']}")
        print(f"🇩🇪 Deutsche Keywords: {stats['de_keywords_total']}")
        print(f"🇬🇧 Englische Keywords: {stats['en_keywords_total']}")
        print(f"🌍 Kombinierte Keywords: {stats['combined_keywords_total']}")
        print(f"🔗 Sprach-Mappings: {len(results['language_mappings'])}")
        
        if results['language_mappings']:
            print(f"\n🌐 Beispiel Sprach-Mappings:")
            for i, (de, en) in enumerate(list(results['language_mappings'].items())[:10], 1):
                print(f"   {i}. {de} → {en}")
        
        # DB-Statistiken
        try:
            db_stats = self.db.get_tag_statistics()
            print(f"\n📊 Datenbank nach Scraping:")
            print(f"   🖼️ Bilder: {db_stats['total_images']}")
            print(f"   🏷️ Tags: {db_stats['total_tags']}")
            print(f"   🔤 Einzigartige Tags: {db_stats['unique_tags']}")
        except:
            pass


def main():
    """Hauptfunktion für bilinguales Scraping"""
    import sys
    
    scraper = BilingualGettyScraper()
    
    # Test URLs - sowohl deutsche als auch englische
    test_urls = [
        "https://www.gettyimages.de/detail/foto/business-people-working-together-lizenzfreies-bild/1234567890",
        "https://www.gettyimages.com/detail/photo/business-meeting-royalty-free-image/1234567890",
        # Weitere URLs können hier hinzugefügt werden
    ]
    
    if len(sys.argv) > 1:
        # URLs aus Kommandozeile
        urls = sys.argv[1:]
    else:
        # Standard Test-URLs verwenden (falls vorhanden)
        urls = []
        print("ℹ️ Keine URLs angegeben. Verwende bekannte URLs aus der Datenbank...")
        
        # Bekannte URLs aus der Datenbank laden
        try:
            db = GettyTagDatabase()
            existing_images = db.get_all_images()
            urls = [img['url'] for img in existing_images[:10] if img.get('url')]
            print(f"📋 {len(urls)} URLs aus Datenbank geladen")
        except:
            print("⚠️ Keine URLs verfügbar. Bitte URLs als Parameter angeben.")
            return
    
    if urls:
        max_images = 20  # Standard: 20 Bilder
        if '--max' in sys.argv:
            try:
                max_idx = sys.argv.index('--max')
                max_images = int(sys.argv[max_idx + 1])
            except:
                pass
        
        results = scraper.bulk_scrape_bilingual(urls, max_images=max_images)
    else:
        print("❌ Keine URLs zum Scraping verfügbar")


if __name__ == "__main__":
    main()