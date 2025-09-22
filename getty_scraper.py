"""
Getty Images Tag Scraper
Erstellt eine Datenbank mit Getty-Bildern und deren Tags
"""

import requests
import sqlite3
import json
from datetime import datetime
import time
import os
from typing import List, Dict, Any

class GettyTagDatabase:
    def __init__(self, db_path: str = "getty_tags.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialisiert die SQLite-Datenbank"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Tabelle für Bilder
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS images (
                id TEXT PRIMARY KEY,
                title TEXT,
                description TEXT,
                url TEXT,
                thumb_url TEXT,
                keywords TEXT,  -- JSON string mit allen Tags
                category TEXT,
                date_added DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Tabelle für einzelne Tags (normalisiert)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tags (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tag_name TEXT UNIQUE,
                frequency INTEGER DEFAULT 1,
                category TEXT
            )
        """)
        
        # Verbindungstabelle für Bild-Tag-Beziehungen
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS image_tags (
                image_id TEXT,
                tag_id INTEGER,
                FOREIGN KEY (image_id) REFERENCES images (id),
                FOREIGN KEY (tag_id) REFERENCES tags (id),
                PRIMARY KEY (image_id, tag_id)
            )
        """)
        
        conn.commit()
        conn.close()
    
    def get_tag_statistics(self) -> Dict[str, Any]:
        """Gibt aggregierte Statistikwerte zur Datenbank zurück."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        stats = {
            "total_images": 0,
            "total_tags": 0,
            "unique_tags": 0,
            "top_tags": []
        }
        try:
            cursor.execute("SELECT COUNT(*) FROM images")
            stats["total_images"] = cursor.fetchone()[0] or 0
            # Gesamtanzahl Tag-Zuordnungen über image_tags
            cursor.execute("SELECT COUNT(*) FROM image_tags")
            stats["total_tags"] = cursor.fetchone()[0] or 0
            # Anzahl einzigartiger Tags
            cursor.execute("SELECT COUNT(*) FROM tags")
            stats["unique_tags"] = cursor.fetchone()[0] or 0
            # Top-Tags
            cursor.execute("SELECT tag_name, frequency FROM tags ORDER BY frequency DESC LIMIT 10")
            stats["top_tags"] = cursor.fetchall()
        finally:
            conn.close()
        return stats
    
    def add_image_with_tags(self, image_data: Dict[str, Any]):
        """Fügt ein Bild mit Tags zur Datenbank hinzu"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Bild hinzufügen
            cursor.execute("""
                INSERT OR REPLACE INTO images 
                (id, title, description, url, thumb_url, keywords, category)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                image_data['id'],
                image_data.get('title', ''),
                image_data.get('description', ''),
                image_data.get('url', ''),
                image_data.get('thumb_url', ''),
                json.dumps(image_data.get('keywords', [])),
                image_data.get('category', '')
            ))
            
            # Tags verarbeiten
            for keyword in image_data.get('keywords', []):
                # Tag hinzufügen oder Frequenz erhöhen
                cursor.execute("""
                    INSERT INTO tags (tag_name, category) VALUES (?, ?)
                    ON CONFLICT(tag_name) DO UPDATE SET frequency = frequency + 1
                """, (keyword.lower().strip(), image_data.get('category', '')))
                
                # Tag-ID abrufen
                cursor.execute("SELECT id FROM tags WHERE tag_name = ?", (keyword.lower().strip(),))
                tag_id = cursor.fetchone()[0]
                
                # Bild-Tag-Verbindung hinzufügen
                cursor.execute("""
                    INSERT OR IGNORE INTO image_tags (image_id, tag_id)
                    VALUES (?, ?)
                """, (image_data['id'], tag_id))
            
            conn.commit()
            print(f"✅ Bild '{image_data['id']}' mit {len(image_data.get('keywords', []))} Tags hinzugefügt")
            
        except Exception as e:
            print(f"❌ Fehler beim Hinzufügen von Bild {image_data.get('id', 'unknown')}: {e}")
            conn.rollback()
        finally:
            conn.close()
    
    def get_popular_tags(self, limit: int = 100) -> List[tuple]:
        """Gibt die häufigsten Tags zurück"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT tag_name, frequency 
            FROM tags 
            ORDER BY frequency DESC 
            LIMIT ?
        """, (limit,))
        
        result = cursor.fetchall()
        conn.close()
        return result
    
    def search_similar_tags(self, keywords: List[str], limit: int = 20) -> List[str]:
        """Findet ähnliche Tags basierend auf Eingabe-Keywords"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Suche nach Bildern mit ähnlichen Keywords
        placeholders = ','.join(['?' for _ in keywords])
        cursor.execute(f"""
            SELECT DISTINCT t.tag_name, t.frequency
            FROM tags t
            JOIN image_tags it ON t.id = it.tag_id
            JOIN images i ON it.image_id = i.id
            WHERE i.keywords LIKE '%' || ? || '%'
            OR t.tag_name IN ({placeholders})
            ORDER BY t.frequency DESC
            LIMIT ?
        """, [' '.join(keywords)] + keywords + [limit])
        
        result = [tag[0] for tag in cursor.fetchall()]
        conn.close()
        return result

class GettyImagesScraper:
    """
    WICHTIG: Dies ist nur ein Beispiel-Framework!
    Für echte Getty-Daten benötigst du:
    1. Getty Images API Key (kostenpflichtig)
    2. Kommerzielle Lizenz
    3. Einhaltung der Nutzungsbedingungen
    """
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key
        self.base_url = "https://api.gettyimages.com/v3"
        self.headers = {
            "Api-Key": api_key if api_key else "DEIN_API_KEY_HIER"
        }
    
    def search_images(self, query: str, per_page: int = 50) -> List[Dict]:
        """Sucht Bilder über Getty Images API"""
        if not self.api_key or self.api_key == "DEIN_API_KEY_HIER":
            print("⚠️ Kein gültiger Getty Images API Key vorhanden")
            return self._generate_mock_data(query, per_page)
        
        url = f"{self.base_url}/search/images"
        params = {
            "phrase": query,
            "page_size": per_page,
            "fields": "keywords,title,caption,thumb,preview"
        }
        
        try:
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            
            data = response.json()
            return self._process_getty_response(data)
            
        except Exception as e:
            print(f"❌ Fehler bei Getty API: {e}")
            return []
    
    def _generate_mock_data(self, query: str, count: int) -> List[Dict]:
        """Generiert Mock-Daten für Testzwecke"""
        print(f"📝 Generiere Mock-Daten für Query: '{query}'")
        
        # Beispiel Getty-Tags basierend auf häufigen Kategorien
        sample_tags_by_category = {
            "business": ["teamwork", "meeting", "office", "corporate", "professional", "handshake", "strategy", "success"],
            "nature": ["landscape", "forest", "mountain", "ocean", "sunset", "wildlife", "environmental", "scenic"],
            "technology": ["innovation", "digital", "computer", "smartphone", "connectivity", "future", "artificial intelligence"],
            "people": ["lifestyle", "portrait", "family", "diversity", "happiness", "community", "friendship"],
            "food": ["healthy eating", "cuisine", "ingredients", "cooking", "restaurant", "organic", "fresh"],
        }
        
        mock_images = []
        for i in range(min(count, 10)):  # Limitiert auf 10 Mock-Bilder
            category = query.lower() if query.lower() in sample_tags_by_category else "business"
            base_tags = sample_tags_by_category.get(category, sample_tags_by_category["business"])
            
            # Zufällige Tags auswählen
            import random
            selected_tags = random.sample(base_tags, min(5, len(base_tags)))
            selected_tags.append(query)  # Original Query hinzufügen
            
            mock_images.append({
                "id": f"mock_{query}_{i}",
                "title": f"{query.title()} Stock Photo {i+1}",
                "description": f"Professional stock photo related to {query}",
                "url": f"https://example.com/getty/{query}_{i}.jpg",
                "thumb_url": f"https://example.com/getty/thumb_{query}_{i}.jpg",
                "keywords": selected_tags,
                "category": category
            })
        
        return mock_images
    
    def _process_getty_response(self, data: Dict) -> List[Dict]:
        """Verarbeitet Getty API Response"""
        images = []
        
        for image in data.get("images", []):
            processed_image = {
                "id": image.get("id", ""),
                "title": image.get("title", ""),
                "description": image.get("caption", ""),
                "url": image.get("display_sizes", [{}])[-1].get("uri", ""),
                "thumb_url": image.get("thumb", {}).get("uri", ""),
                "keywords": [kw.get("text", "") for kw in image.get("keywords", [])],
                "category": "general"
            }
            images.append(processed_image)
        
        return images

def build_getty_database():
    """Hauptfunktion zum Aufbau der Getty-Tags-Datenbank"""
    print("🚀 Starte Aufbau der Getty-Tags-Datenbank...")
    
    # Initialisiere Komponenten
    database = GettyTagDatabase()
    scraper = GettyImagesScraper()  # Ohne API Key für Mock-Daten
    
    # Kategorien für die Suche
    search_queries = [
        "business meeting", "nature landscape", "technology innovation",
        "family portrait", "food photography", "urban architecture",
        "sports action", "travel destination", "medical healthcare",
        "education learning", "artistic creative", "industrial manufacturing"
    ]
    
    for query in search_queries:
        print(f"\n📸 Suche Bilder für: '{query}'")
        
        # Bilder von Getty abrufen (oder Mock-Daten)
        images = scraper.search_images(query, per_page=20)
        
        # Bilder zur Datenbank hinzufügen
        for image in images:
            database.add_image_with_tags(image)
        
        # Kurze Pause zwischen Anfragen
        time.sleep(1)
    
    # Statistiken anzeigen
    popular_tags = database.get_popular_tags(20)
    print(f"\n📊 Top 20 häufigste Tags:")
    for tag, freq in popular_tags:
        print(f"   • {tag}: {freq}x")

if __name__ == "__main__":
    build_getty_database()