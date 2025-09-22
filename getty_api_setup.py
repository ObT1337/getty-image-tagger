"""
Getty Images API Setup und Integration
Schritt-für-Schritt Anleitung zur API-Konfiguration
"""

import os
import requests
import json
from typing import Dict, List, Optional
import time

class GettyAPISetup:
    """Setup-Klasse für Getty Images API"""
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.environ.get('GETTY_API_KEY')
        self.base_url = "https://api.gettyimages.com/v3"
        self.headers = self._get_headers()
    
    def _get_headers(self) -> Dict[str, str]:
        """Erstellt API-Headers"""
        if not self.api_key:
            return {}
        
        return {
            "Api-Key": self.api_key,
            "Accept": "application/json",
            "User-Agent": "Getty-Image-Tagger/1.0"
        }
    
    def test_connection(self) -> bool:
        """Testet API-Verbindung"""
        if not self.api_key:
            print("❌ Kein API-Key konfiguriert!")
            return False
        
        try:
            # Test mit einfacher Search-Anfrage
            response = requests.get(
                f"{self.base_url}/search/images",
                headers=self.headers,
                params={"phrase": "business", "page_size": 1},
                timeout=10
            )
            
            if response.status_code == 200:
                print("✅ Getty API-Verbindung erfolgreich!")
                data = response.json()
                print(f"📊 {data.get('result_count', 0)} Bilder gefunden")
                return True
            elif response.status_code == 401:
                print("❌ API-Key ungültig oder abgelaufen")
                return False
            elif response.status_code == 403:
                print("❌ Keine Berechtigung für diese API")
                return False
            else:
                print(f"❌ API-Fehler: {response.status_code}")
                print(f"Response: {response.text}")
                return False
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Verbindungsfehler: {e}")
            return False
    
    def get_search_results(self, query: str, limit: int = 10) -> List[Dict]:
        """Holt Suchergebnisse von Getty"""
        if not self.api_key:
            print("⚠️ Kein API-Key - verwende Mock-Daten")
            return self._get_mock_results(query, limit)
        
        try:
            params = {
                "phrase": query,
                "page_size": min(limit, 100),  # Getty max: 100
                "fields": "id,title,caption,keywords,thumb,preview,display_sizes"
            }
            
            response = requests.get(
                f"{self.base_url}/search/images",
                headers=self.headers,
                params=params,
                timeout=15
            )
            
            if response.status_code == 200:
                data = response.json()
                return self._process_results(data.get("images", []))
            else:
                print(f"API-Fehler: {response.status_code}")
                return []
                
        except Exception as e:
            print(f"Search-Fehler: {e}")
            return []
    
    def _process_results(self, images: List[Dict]) -> List[Dict]:
        """Verarbeitet Getty API-Ergebnisse"""
        processed = []
        
        for img in images:
            processed.append({
                "id": img.get("id", ""),
                "title": img.get("title", ""),
                "description": img.get("caption", ""),
                "keywords": [kw.get("text", "") for kw in img.get("keywords", [])],
                "thumb_url": img.get("thumb", {}).get("uri", ""),
                "preview_url": self._get_preview_url(img),
                "source": "getty_api"
            })
        
        return processed
    
    def _get_preview_url(self, img: Dict) -> str:
        """Extrahiert Preview-URL aus Getty-Response"""
        display_sizes = img.get("display_sizes", [])
        if display_sizes:
            # Mittlere Größe bevorzugen
            for size in display_sizes:
                if size.get("name") in ["comp", "preview", "medium"]:
                    return size.get("uri", "")
            # Fallback: erste verfügbare Größe
            return display_sizes[0].get("uri", "")
        return ""
    
    def _get_mock_results(self, query: str, limit: int) -> List[Dict]:
        """Mock-Daten wenn kein API-Key"""
        mock_keywords_by_query = {
            "business": ["corporate", "meeting", "office", "professional", "teamwork"],
            "nature": ["landscape", "forest", "mountain", "scenic", "environmental"],
            "technology": ["innovation", "digital", "computer", "modern", "future"],
            "people": ["portrait", "lifestyle", "diversity", "happiness", "family"]
        }
        
        base_keywords = mock_keywords_by_query.get(
            query.lower(), 
            ["stock photo", "professional", "quality"]
        )
        
        results = []
        for i in range(min(limit, 5)):
            results.append({
                "id": f"mock_{query}_{i}",
                "title": f"{query.title()} Stock Photo {i+1}",
                "description": f"Professional {query} stock photography",
                "keywords": base_keywords + [query],
                "thumb_url": f"https://via.placeholder.com/150?text={query}+{i+1}",
                "preview_url": f"https://via.placeholder.com/500?text={query}+{i+1}",
                "source": "mock_data"
            })
        
        return results
    
    def save_to_database(self, results: List[Dict], category: str = "general"):
        """Speichert Ergebnisse in Getty-Tags-Datenbank"""
        try:
            from getty_scraper import GettyTagDatabase
            
            db = GettyTagDatabase()
            
            for result in results:
                image_data = {
                    "id": result["id"],
                    "title": result["title"],
                    "description": result["description"], 
                    "url": result.get("preview_url", ""),
                    "thumb_url": result.get("thumb_url", ""),
                    "keywords": result["keywords"],
                    "category": category
                }
                
                db.add_image_with_tags(image_data)
            
            print(f"✅ {len(results)} Bilder zur Datenbank hinzugefügt")
            
        except ImportError:
            print("❌ Getty-Datenbank nicht verfügbar")

def setup_api_key():
    """Interaktives Setup für API-Key"""
    print("🔑 Getty Images API-Key Setup")
    print("=" * 40)
    
    current_key = os.environ.get('GETTY_API_KEY')
    if current_key:
        print(f"✅ API-Key bereits gesetzt: {current_key[:8]}...")
        test_existing = input("🤔 Bestehenden Key testen? (j/N): ").lower()
        if test_existing == 'j':
            setup = GettyAPISetup(current_key)
            setup.test_connection()
            return current_key
    
    print("\n📋 Getty API-Key Anweisungen:")
    print("1. Gehe zu: https://developers.gettyimages.com/")
    print("2. Melde dich mit deinem Getty-Account an")
    print("3. Erstelle eine neue App: 'Getty Image Tagger'")
    print("4. Kopiere den API-Key")
    
    api_key = input("\n🔑 Getty API-Key eingeben (oder Enter für Mock-Daten): ").strip()
    
    if api_key:
        # Key testen
        setup = GettyAPISetup(api_key)
        if setup.test_connection():
            # Key als Environment Variable setzen
            print(f"\n💾 API-Key setzen:")
            print(f"export GETTY_API_KEY='{api_key}'")
            print("Oder in ~/.zshrc/.bashrc hinzufügen für permanente Speicherung")
            
            # Temporär für diese Session setzen
            os.environ['GETTY_API_KEY'] = api_key
            return api_key
        else:
            print("❌ API-Key funktioniert nicht")
            return None
    else:
        print("ℹ️  Verwende Mock-Daten ohne echte Getty-API")
        return None

def demo_api_usage():
    """Demo der Getty API-Nutzung"""
    print("\n🎯 Getty API Demo")
    print("=" * 20)
    
    # API-Key setup
    api_key = setup_api_key()
    
    if not api_key:
        print("⚠️ Kein gültiger API-Key - Demo mit Mock-Daten")
    
    # API-Instanz erstellen
    getty_api = GettyAPISetup(api_key)
    
    # Verschiedene Suchanfragen testen
    queries = ["business meeting", "technology", "nature landscape"]
    
    for query in queries:
        print(f"\n🔍 Suche nach: '{query}'")
        results = getty_api.get_search_results(query, limit=3)
        
        if results:
            print(f"📸 {len(results)} Ergebnisse gefunden:")
            for i, result in enumerate(results, 1):
                print(f"  {i}. {result['title']}")
                print(f"     Keywords: {', '.join(result['keywords'][:5])}")
                print(f"     Source: {result['source']}")
            
            # Zur Datenbank hinzufügen
            category = query.split()[0]  # Erste Wort als Kategorie
            getty_api.save_to_database(results, category)
        else:
            print("❌ Keine Ergebnisse")

if __name__ == "__main__":
    demo_api_usage()