#!/usr/bin/env python3
"""
Getty Similarity Tagger
Taggt neue Bilder nur mit Tags die bereits in der Getty-Datenbank sind,
basierend auf Ähnlichkeit zu bereits gescrapten Bildern
"""

from getty_scraper import GettyTagDatabase
import sqlite3
import json
from typing import List, Dict, Tuple
from collections import Counter
import re

class GettySimilarityTagger:
    def __init__(self):
        self.db = GettyTagDatabase()
        self.available_tags = self._load_available_tags()
        self.image_tag_profiles = self._load_image_profiles()
        
    def _load_available_tags(self) -> List[str]:
        """Lädt alle verfügbaren Tags aus der Getty-Datenbank"""
        with sqlite3.connect(self.db.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT DISTINCT tag_name FROM tags ORDER BY frequency DESC")
            tags = [row[0] for row in cursor.fetchall()]
        
        print(f"🏷️ {len(tags)} verfügbare Getty-Tags geladen")
        return tags
    
    def _load_image_profiles(self) -> Dict[str, Dict]:
        """Lädt alle Bild-Tag-Profile aus der Datenbank"""
        profiles = {}
        
        with sqlite3.connect(self.db.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT i.id, i.title, i.description, i.category, i.keywords,
                       GROUP_CONCAT(t.tag_name, '|') as tags
                FROM images i
                LEFT JOIN image_tags it ON i.id = it.image_id
                LEFT JOIN tags t ON it.tag_id = t.id
                GROUP BY i.id
            """)
            
            for row in cursor.fetchall():
                img_id, title, description, category, keywords_json, tags_str = row
                
                # Keywords aus JSON parsen
                keywords = []
                if keywords_json:
                    try:
                        keywords = json.loads(keywords_json)
                    except:
                        pass
                
                # Tags splitten
                tags = tags_str.split('|') if tags_str else []
                
                profiles[img_id] = {
                    'title': title or '',
                    'description': description or '',
                    'category': category or '',
                    'keywords': keywords,
                    'tags': tags,
                    'text_content': f"{title} {description} {' '.join(keywords)}".lower()
                }
        
        print(f"📸 {len(profiles)} Bild-Profile geladen")
        return profiles
    
    def extract_text_features(self, text: str) -> List[str]:
        """Extrahiert Text-Features für Ähnlichkeitsvergleich"""
        if not text:
            return []
        
        text = text.lower()
        
        # Wörter extrahieren (mindestens 3 Zeichen)
        words = re.findall(r'\b[a-zA-ZäöüßÄÖÜ]{3,}\b', text)
        
        # Häufige unwichtige Wörter entfernen
        stop_words = {
            'der', 'die', 'das', 'und', 'oder', 'aber', 'mit', 'von', 'zu', 'im', 'am', 'auf', 'für',
            'ein', 'eine', 'einer', 'einem', 'den', 'des', 'dem', 'sich', 'nicht', 'auch', 'wie',
            'bei', 'nach', 'über', 'unter', 'durch', 'vor', 'aus', 'an', 'stock', 'foto', 'bild',
            'fotografie', 'getty', 'images', 'lizenzfrei', 'illustration', 'grafik'
        }
        
        words = [w for w in words if w not in stop_words and len(w) > 2]
        return words
    
    def calculate_similarity(self, text1_features: List[str], text2_features: List[str]) -> float:
        """Berechnet Ähnlichkeit zwischen zwei Feature-Listen"""
        if not text1_features or not text2_features:
            return 0.0
        
        set1 = set(text1_features)
        set2 = set(text2_features)
        
        # Jaccard-Ähnlichkeit
        intersection = len(set1 & set2)
        union = len(set1 | set2)
        
        if union == 0:
            return 0.0
        
        return intersection / union
    
    def find_similar_images(self, input_text: str, top_k: int = 10) -> List[Tuple[str, float, List[str]]]:
        """Findet ähnliche Bilder zu einem Input-Text"""
        input_features = self.extract_text_features(input_text)
        
        if not input_features:
            return []
        
        similarities = []
        
        for img_id, profile in self.image_tag_profiles.items():
            profile_features = self.extract_text_features(profile['text_content'])
            similarity = self.calculate_similarity(input_features, profile_features)
            
            if similarity > 0:  # Nur ähnliche Bilder
                similarities.append((img_id, similarity, profile['tags']))
        
        # Nach Ähnlichkeit sortieren
        similarities.sort(key=lambda x: x[1], reverse=True)
        return similarities[:top_k]
    
    def suggest_tags_for_text(self, input_text: str, max_tags: int = 10) -> List[Tuple[str, float]]:
        """Schlägt Tags für einen Text vor basierend auf ähnlichen Bildern"""
        similar_images = self.find_similar_images(input_text, top_k=20)
        
        if not similar_images:
            print("❌ Keine ähnlichen Bilder gefunden")
            return []
        
        print(f"🔍 {len(similar_images)} ähnliche Bilder gefunden")
        
        # Tag-Häufigkeiten aus ähnlichen Bildern sammeln
        tag_scores = Counter()
        
        for img_id, similarity, tags in similar_images:
            for tag in tags:
                if tag in self.available_tags:  # Nur verfügbare Tags
                    tag_scores[tag] += similarity
        
        # Top Tags mit Scores zurückgeben
        top_tags = tag_scores.most_common(max_tags)
        
        # Normalisieren der Scores
        if top_tags:
            max_score = top_tags[0][1]
            top_tags = [(tag, score/max_score) for tag, score in top_tags]
        
        return top_tags
    
    def tag_new_image(self, title: str, description: str = "", max_tags: int = 10) -> Dict:
        """Taggt ein neues Bild basierend auf Titel und Beschreibung"""
        input_text = f"{title} {description}".strip()
        
        print(f"🖼️ Tagging Bild: '{title[:50]}...'")
        print(f"📝 Input: '{input_text[:100]}...'")
        
        # Tags vorschlagen
        suggested_tags = self.suggest_tags_for_text(input_text, max_tags)
        
        if not suggested_tags:
            return {
                'input_text': input_text,
                'suggested_tags': [],
                'similar_images': [],
                'message': 'Keine passenden Tags gefunden'
            }
        
        # Ähnliche Bilder für Transparenz
        similar_images = self.find_similar_images(input_text, top_k=5)
        
        result = {
            'input_text': input_text,
            'suggested_tags': suggested_tags,
            'similar_images': [(img_id, sim, self.image_tag_profiles[img_id]['title']) 
                              for img_id, sim, _ in similar_images],
            'message': f'{len(suggested_tags)} Getty-Tags vorgeschlagen'
        }
        
        # Ergebnisse anzeigen
        print(f"🏷️ Vorgeschlagene Tags ({len(suggested_tags)}):")
        for i, (tag, score) in enumerate(suggested_tags, 1):
            print(f"   {i:2}. '{tag}' (Konfidenz: {score:.2f})")
        
        print(f"🔗 Basierend auf ähnlichen Bildern:")
        for img_id, similarity, img_title in result['similar_images']:
            print(f"   • {similarity:.2f}: {img_title[:50]}...")
        
        return result
    
    def demo_tagging(self):
        """Demo mit verschiedenen Beispiel-Bildern"""
        test_cases = [
            {
                'title': 'Business team meeting in modern office',
                'description': 'Professional businesspeople discussing strategy in conference room'
            },
            {
                'title': 'Beautiful mountain landscape at sunset',
                'description': 'Scenic nature view with trees and water reflection'
            },
            {
                'title': 'Smiling family portrait outdoors',
                'description': 'Happy family with children in park setting'
            },
            {
                'title': 'Chef cooking in restaurant kitchen',
                'description': 'Professional cook preparing healthy food'
            },
            {
                'title': 'Modern architecture skyscraper downtown',
                'description': 'Urban building with glass facade in city center'
            }
        ]
        
        print("🎯 GETTY SIMILARITY TAGGER - DEMO")
        print("=" * 60)
        
        for i, test_case in enumerate(test_cases, 1):
            print(f"\n🧪 Test {i}/{len(test_cases)}")
            print("-" * 40)
            
            result = self.tag_new_image(
                test_case['title'], 
                test_case['description'],
                max_tags=8
            )
            
            print()  # Leerzeile zwischen Tests

def main():
    """Hauptfunktion für Similarity Tagger"""
    tagger = GettySimilarityTagger()
    
    print("🚀 Getty Similarity Tagger bereit!")
    print(f"📊 Verfügbare Tags: {len(tagger.available_tags)}")
    print(f"🖼️ Referenz-Bilder: {len(tagger.image_tag_profiles)}")
    
    # Demo ausführen
    tagger.demo_tagging()

if __name__ == "__main__":
    main()