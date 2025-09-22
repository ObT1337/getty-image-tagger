#!/usr/bin/env python3
"""
Getty Images Web Scraper
Extrahiert Tags und Metadaten direkt von Getty Images Webseiten
"""

import requests
from bs4 import BeautifulSoup
import json
import re
import time
import random
from typing import Dict, List, Optional
from urllib.parse import urljoin, urlparse, parse_qs
import logging

# Setup Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class GettyWebScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'de-DE,de;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })
        
    def scrape_image_details(self, url: str) -> Dict:
        """Extrahiert Details von einer Getty Images Seite"""
        try:
            logger.info(f"Scraping: {url}")
            
            # Kleine Pause um nicht zu aggressiv zu sein
            time.sleep(random.uniform(1, 3))
            
            response = self.session.get(url, timeout=15)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Bilddetails extrahieren
            image_data = {
                'url': url,
                'id': self._extract_image_id(url),
                'title': self._extract_title(soup),
                'description': self._extract_description(soup),
                'keywords': self._extract_keywords(soup),
                'photographer': self._extract_photographer(soup),
                'date_created': self._extract_date(soup),
                'image_type': self._extract_image_type(soup),
                'category': self._extract_category(soup),
                'collections': self._extract_collections(soup),
                'similar_images': self._extract_similar_images(soup),
                'thumb_url': self._extract_thumb_url(soup)
            }
            
            logger.info(f"✅ Erfolgreich gescraped: {len(image_data.get('keywords', []))} Keywords gefunden")
            return image_data
            
        except requests.exceptions.RequestException as e:
            logger.error(f"❌ Request Fehler: {e}")
            return {'error': f'Request failed: {e}', 'url': url}
        except Exception as e:
            logger.error(f"❌ Scraping Fehler: {e}")
            return {'error': f'Scraping failed: {e}', 'url': url}
    
    def _extract_image_id(self, url: str) -> str:
        """Extrahiert Bild-ID aus URL"""
        # Getty URLs haben Format: .../detail/.../bildname/ID
        match = re.search(r'/(\d+)/?$', url)
        return match.group(1) if match else ''
    
    def _extract_title(self, soup: BeautifulSoup) -> str:
        """Extrahiert Bildtitel - UPDATED für spezifische Getty data-testid"""
        # Priorität für data-testid="title"
        title_element = soup.select_one('[data-testid="title"]')
        if title_element:
            title = title_element.get_text().strip()
            if title:
                return title
        
        # Fallback zu anderen Selektoren
        fallback_selectors = [
            'h1[data-testid="asset-title"]',
            'h1.asset-title',
            'h1.AssetTitle', 
            '.asset-detail-title h1',
            'h1'
        ]
        
        for selector in fallback_selectors:
            element = soup.select_one(selector)
            if element:
                title = element.get_text().strip()
                # Nur Getty Images entfernen, Stock-Begriffe behalten
                title = re.sub(r'\s*-\s*Getty Images.*$', '', title)
                if title:
                    return title
        
        # Letzter Fallback: Page Title
        title_tag = soup.find('title')
        if title_tag:
            title = title_tag.get_text().strip()
            # Nur Getty Images entfernen, Stock-Begriffe behalten
            title = re.sub(r'\s*-\s*Getty Images.*$', '', title)
            return title
        
        return 'Unbekannter Titel'
    
    def _extract_description(self, soup: BeautifulSoup) -> str:
        """Extrahiert Bildbeschreibung - UPDATED für spezifische Getty data-testid"""
        # Priorität für data-testid="caption"
        caption_element = soup.select_one('[data-testid="caption"]')
        if caption_element:
            description = caption_element.get_text().strip()
            if description and len(description) > 10:  # Nur wenn sinnvoll lang
                return description
        
        # Fallback zu anderen Selektoren
        fallback_selectors = [
            '[data-testid="asset-caption"]',
            '.asset-caption',
            '.AssetCaption',
            '.asset-detail-caption'
        ]
        
        for selector in fallback_selectors:
            element = soup.select_one(selector)
            if element:
                description = element.get_text().strip()
                if description and len(description) > 10:
                    return description
        
        # Meta description als letzter Fallback
        meta_desc = soup.select_one('meta[name="description"]')
        if meta_desc:
            content = meta_desc.get('content', '').strip()
            # Nur verwenden wenn es nicht nach Getty-Marketing aussieht
            if content and not re.search(r'laden sie|download|getty images|stock-foto', content, re.IGNORECASE):
                return content
        
        return ''
    
    def _extract_keywords(self, soup: BeautifulSoup) -> List[str]:
        """Extrahiert Keywords/Tags - Das ist das Wichtigste!"""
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
        
        # Methode 4: Aus dem Seitentitel extrahieren
        title = self._extract_title(soup)
        if title and title != 'Unbekannter Titel':
            # Häufige Stock-Photo-Begriffe extrahieren
            title_words = re.findall(r'\w+', title.lower())
            stock_keywords = [word for word in title_words if len(word) > 3]
            keywords.update(stock_keywords[:5])  # Max 5 aus Titel
        
        # Methode 5: Aus URL-Pfad extrahieren
        url_text = soup.find('link', rel='canonical')
        if url_text:
            url = url_text.get('href', '')
            # Bildname aus URL extrahieren
            match = re.search(r'/([^/]+)-\d+/?$', url)
            if match:
                image_name = match.group(1)
                # Bindestriche durch Leerzeichen ersetzen und als Keywords verwenden
                name_keywords = image_name.replace('-', ' ').split()
                keywords.update([kw for kw in name_keywords if len(kw) > 3])
        
        # Bereinigung und Filterung
        cleaned_keywords = []
        for keyword in keywords:
            if keyword and len(keyword) > 2:
                # Kommas am Ende entfernen
                clean_keyword = keyword.rstrip(',').strip()
                
                # Häufige unwichtige Begriffe entfernen
                skip_words = {'getty', 'images', 'stock', 'photo', 'image', 'picture', 'foto', 
                             'lizenzfrei', 'illustration', 'vektor', 'bilder', 'der', 'die', 'das',
                             'und', 'oder', 'mit', 'von', 'zu', 'im', 'am', 'auf', 'für'}
                
                if clean_keyword and clean_keyword.lower() not in skip_words:
                    cleaned_keywords.append(clean_keyword)
        
        return list(set(cleaned_keywords))[:20]  # Max 20 Keywords
    
    def _extract_photographer(self, soup: BeautifulSoup) -> str:
        """Extrahiert Fotografen-Information"""
        selectors = [
            '[data-testid="asset-credit"]',
            '.asset-credit',
            '.photographer',
            '.credit',
            '.artist-name'
        ]
        
        for selector in selectors:
            element = soup.select_one(selector)
            if element:
                return element.get_text().strip()
        
        return ''
    
    def _extract_date(self, soup: BeautifulSoup) -> str:
        """Extrahiert Erstellungsdatum"""
        # Verschiedene Möglichkeiten für Datum
        date_selectors = [
            '[data-testid="asset-date"]',
            '.asset-date',
            '.date-created',
            'time[datetime]'
        ]
        
        for selector in date_selectors:
            element = soup.select_one(selector)
            if element:
                if element.name == 'time' and element.get('datetime'):
                    return element.get('datetime')
                return element.get_text().strip()
        
        return ''
    
    def _extract_image_type(self, soup: BeautifulSoup) -> str:
        """Bestimmt Bildtyp (Foto, Illustration, Vektor)"""
        # Aus URL oder Metadaten
        url = soup.find('link', rel='canonical')
        if url:
            url_text = url.get('href', '')
            if 'illustration' in url_text:
                return 'illustration'
            elif 'vektor' in url_text or 'vector' in url_text:
                return 'vector'
        
        return 'photo'
    
    def _extract_category(self, soup: BeautifulSoup) -> str:
        """Extrahiert Hauptkategorie"""
        # Aus Breadcrumbs oder Kategorielinks
        breadcrumbs = soup.select('.breadcrumb a, .breadcrumbs a')
        if breadcrumbs and len(breadcrumbs) > 1:
            return breadcrumbs[-2].get_text().strip()
        
        # Aus Keywords ableiten
        keywords = self._extract_keywords(soup)
        business_keywords = ['business', 'corporate', 'office', 'meeting', 'professional']
        nature_keywords = ['nature', 'landscape', 'forest', 'mountain', 'ocean']
        people_keywords = ['people', 'person', 'family', 'portrait', 'lifestyle']
        
        keyword_text = ' '.join(keywords).lower()
        
        if any(kw in keyword_text for kw in business_keywords):
            return 'business'
        elif any(kw in keyword_text for kw in nature_keywords):
            return 'nature'
        elif any(kw in keyword_text for kw in people_keywords):
            return 'people'
        
        return 'general'
    
    def _extract_collections(self, soup: BeautifulSoup) -> List[str]:
        """Extrahiert Getty-Kollektionen"""
        collections = []
        
        # Verschiedene Selektoren für Kollektionen
        collection_selectors = [
            '.collection-name',
            '.collections a',
            '[data-testid="collections"] a'
        ]
        
        for selector in collection_selectors:
            elements = soup.select(selector)
            for elem in elements:
                collection = elem.get_text().strip()
                if collection:
                    collections.append(collection)
        
        return collections
    
    def _extract_similar_images(self, soup: BeautifulSoup) -> List[str]:
        """Extrahiert URLs ähnlicher Bilder für weiteres Scraping"""
        similar_urls = []
        
        # Getty zeigt ähnliche Bilder
        similar_links = soup.select('a[href*="/detail/"]')
        
        for link in similar_links:
            href = link.get('href')
            if href and '/detail/' in href:
                full_url = urljoin('https://www.gettyimages.de', href)
                if full_url not in similar_urls:
                    similar_urls.append(full_url)
        
        return similar_urls[:10]  # Max 10 ähnliche Bilder
    
    def _extract_thumb_url(self, soup: BeautifulSoup) -> str:
        """Extrahiert Thumbnail-URL"""
        # Open Graph Image
        og_image = soup.find('meta', property='og:image')
        if og_image:
            return og_image.get('content', '')
        
        # Erste img tag mit Getty-URL
        images = soup.find_all('img')
        for img in images:
            src = img.get('src', '')
            if 'gettyimages' in src and ('thumb' in src or 'preview' in src):
                return src
        
        return ''
    
    def search_images(self, query: str, limit: int = 10) -> List[str]:
        """Sucht Bilder auf Getty und gibt URLs zurück"""
        try:
            search_url = f"https://www.gettyimages.de/fotos/{query.replace(' ', '-')}"
            logger.info(f"Suche nach: {search_url}")
            
            response = self.session.get(search_url, timeout=15)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Bild-Links extrahieren
            image_links = []
            link_elements = soup.select('a[href*="/detail/"]')
            
            for link in link_elements:
                href = link.get('href')
                if href:
                    full_url = urljoin('https://www.gettyimages.de', href)
                    if full_url not in image_links:
                        image_links.append(full_url)
            
            return image_links[:limit]
            
        except Exception as e:
            logger.error(f"Search-Fehler: {e}")
            return []

def scrape_sample_images():
    """Demo: Scrapt Beispielbilder"""
    scraper = GettyWebScraper()
    
    # Beispiel-URLs (inklusive der vom User gegebenen)
    sample_urls = [
        "https://www.gettyimages.de/detail/illustration/otherworldly-landscape-lizenfreie-illustration/2230951777",
        # Weitere URLs können hier hinzugefügt werden
    ]
    
    print("🕷️ Getty Web Scraper Demo")
    print("=" * 40)
    
    for url in sample_urls:
        print(f"\n📸 Scraping: {url}")
        data = scraper.scrape_image_details(url)
        
        if 'error' in data:
            print(f"❌ Fehler: {data['error']}")
            continue
            
        print(f"✅ Titel: {data['title']}")
        print(f"📝 Beschreibung: {data['description'][:100]}...")
        print(f"🏷️ Keywords ({len(data['keywords'])}): {', '.join(data['keywords'][:10])}")
        print(f"📷 Fotograf: {data['photographer']}")
        print(f"📅 Datum: {data['date_created']}")
        print(f"🎨 Typ: {data['image_type']}")
        print(f"📂 Kategorie: {data['category']}")
        
        # Zur Datenbank hinzufügen
        try:
            from getty_scraper import GettyTagDatabase
            db = GettyTagDatabase()
            
            image_data = {
                'id': f"scraped_{data['id']}",
                'title': data['title'],
                'description': data['description'],
                'url': data['url'],
                'thumb_url': data['thumb_url'],
                'keywords': data['keywords'],
                'category': data['category']
            }
            
            db.add_image_with_tags(image_data)
            print(f"💾 Zur Datenbank hinzugefügt")
            
        except Exception as e:
            print(f"⚠️ Datenbank-Fehler: {e}")

if __name__ == "__main__":
    scrape_sample_images()