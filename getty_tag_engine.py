"""
Getty-konformer Tag-Generator
Integriert Getty-Tags-Datenbank mit BLIP Bildanalyse
"""

import sqlite3
import json
from typing import List, Dict, Tuple
import re
from difflib import SequenceMatcher
from collections import Counter

class GettyTagEngine:
    def __init__(self, db_path: str = "getty_tags.db"):
        self.db_path = db_path
        self.common_getty_tags = self._load_common_getty_tags()
    
    def _load_common_getty_tags(self) -> Dict[str, List[str]]:
        """Lädt häufige Getty-Tags nach Kategorien"""
        return {
            "people": [
                "portrait", "lifestyle", "happiness", "smiling", "family", "diversity", 
                "teamwork", "professional", "casual clothing", "looking at camera",
                "adult", "young adult", "middle aged", "senior adult", "child"
            ],
            "business": [
                "corporate", "office", "meeting", "teamwork", "strategy", "success",
                "handshake", "presentation", "conference", "businessman", "businesswoman",
                "leadership", "innovation", "partnership", "growth", "planning"
            ],
            "technology": [
                "innovation", "digital", "computer", "smartphone", "connectivity", "internet",
                "artificial intelligence", "future", "modern", "wireless", "data",
                "software", "programming", "cyber", "tech startup"
            ],
            "nature": [
                "landscape", "scenic", "environmental", "sunset", "sunrise", "mountain",
                "forest", "ocean", "wildlife", "natural beauty", "conservation",
                "outdoor", "peaceful", "serene", "majestic"
            ],
            "food": [
                "healthy eating", "cuisine", "ingredients", "cooking", "restaurant",
                "organic", "fresh", "gourmet", "preparation", "nutrition",
                "dining", "culinary", "homemade", "farm to table"
            ],
            "concepts": [
                "success", "growth", "teamwork", "innovation", "creativity", "leadership",
                "strategy", "progress", "achievement", "collaboration", "vision",
                "opportunity", "excellence", "quality", "efficiency"
            ]
        }
    
    def similarity(self, a: str, b: str) -> float:
        """Berechnet Ähnlichkeit zwischen zwei Strings"""
        return SequenceMatcher(None, a.lower(), b.lower()).ratio()
    
    def get_getty_tags_from_db(self, keywords: List[str], limit: int = 10) -> List[str]:
        """Holt ähnliche Tags aus der Getty-Datenbank"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Suche nach ähnlichen Tags
            all_matches = []
            for keyword in keywords:
                cursor.execute("""
                    SELECT tag_name, frequency 
                    FROM tags 
                    WHERE tag_name LIKE ? OR tag_name LIKE ?
                    ORDER BY frequency DESC
                    LIMIT ?
                """, (f"%{keyword}%", f"{keyword}%", limit))
                
                matches = cursor.fetchall()
                all_matches.extend(matches)
            
            conn.close()
            
            # Sortiere nach Häufigkeit und entferne Duplikate
            tag_counter = Counter(tag for tag, _ in all_matches)
            return [tag for tag, _ in tag_counter.most_common(limit)]
            
        except Exception as e:
            print(f"Fehler beim Zugriff auf Getty-DB: {e}")
            return []
    
    def map_to_getty_tags(self, raw_tags: List[str]) -> List[str]:
        """Mappt rohe Tags zu Getty-konformen Tags"""
        getty_tags = set()
        
        # 1. Direkte Suche in der Datenbank (falls vorhanden)
        db_tags = self.get_getty_tags_from_db(raw_tags)
        getty_tags.update(db_tags)
        
        # 2. Mapping über vordefinierte Getty-Tags
        for raw_tag in raw_tags:
            raw_tag_clean = raw_tag.lower().strip()
            
            # Für jede Kategorie prüfen
            for category, category_tags in self.common_getty_tags.items():
                for getty_tag in category_tags:
                    # Direkte Übereinstimmung
                    if raw_tag_clean == getty_tag.lower():
                        getty_tags.add(getty_tag)
                        continue
                    
                    # Teilstring-Übereinstimmung
                    if raw_tag_clean in getty_tag.lower() or getty_tag.lower() in raw_tag_clean:
                        getty_tags.add(getty_tag)
                        continue
                    
                    # Ähnlichkeitssuche
                    if self.similarity(raw_tag_clean, getty_tag) > 0.8:
                        getty_tags.add(getty_tag)
        
        # 3. Konzeptuelle Mappings
        concept_mappings = {
            # Gefühle/Emotionen
            "happy": "happiness", "smile": "smiling", "joy": "happiness",
            "sad": "contemplation", "serious": "professional",
            
            # Objekte
            "computer": "technology", "laptop": "computer", "phone": "smartphone",
            "car": "transportation", "building": "architecture",
            
            # Aktivitäten
            "working": "professional", "eating": "dining", "walking": "lifestyle",
            "talking": "communication", "reading": "education",
            
            # Eigenschaften
            "young": "young adult", "old": "senior adult", "new": "modern",
            "green": "environmental", "blue": "corporate", "bright": "illuminated"
        }
        
        for raw_tag in raw_tags:
            mapped = concept_mappings.get(raw_tag.lower())
            if mapped:
                getty_tags.add(mapped)
        
        return list(getty_tags)[:15]  # Max 15 Tags
    
    def enhance_with_context(self, tags: List[str], image_context: Dict = None) -> List[str]:
        """Erweitert Tags basierend auf Bildkontext"""
        enhanced_tags = set(tags)
        
        if not image_context:
            return list(enhanced_tags)
        
        # Kontext-basierte Ergänzungen
        if image_context.get("has_people", False):
            enhanced_tags.update(["people", "lifestyle"])
        
        if image_context.get("indoor", False):
            enhanced_tags.add("indoor")
        elif image_context.get("outdoor", False):
            enhanced_tags.add("outdoor")
        
        if image_context.get("business_setting", False):
            enhanced_tags.update(["corporate", "professional", "business"])
        
        return list(enhanced_tags)[:20]
    
    def get_tag_suggestions(self, blip_caption: str, raw_tags: List[str] = None) -> Dict[str, any]:
        """Hauptfunktion: Generiert Getty-konforme Tag-Vorschläge"""
        
        # 1. Tags aus BLIP Caption extrahieren
        if not raw_tags:
            raw_tags = self._extract_tags_from_caption(blip_caption)
        
        # 2. Zu Getty-Tags mappen  
        getty_tags = self.map_to_getty_tags(raw_tags)
        
        # 3. Kontext analysieren
        context = self._analyze_image_context(blip_caption)
        
        # 4. Mit Kontext erweitern
        final_tags = self.enhance_with_context(getty_tags, context)
        
        # 5. Nach Getty-Relevanz sortieren
        sorted_tags = self._rank_tags_by_getty_relevance(final_tags)
        
        return {
            "original_caption": blip_caption,
            "raw_tags": raw_tags,
            "getty_tags": sorted_tags[:12],  # Top 12 Tags
            "confidence_scores": self._calculate_confidence_scores(sorted_tags[:12]),
            "context": context
        }
    
    def _extract_tags_from_caption(self, caption: str) -> List[str]:
        """Extrahiert relevante Wörter aus BLIP Caption"""
        # Stopwörter entfernen
        stopwords = {
            'a', 'an', 'and', 'are', 'as', 'at', 'be', 'by', 'for', 'from',
            'has', 'he', 'in', 'is', 'it', 'its', 'of', 'on', 'that', 'the',
            'to', 'was', 'were', 'will', 'with', 'there', 'here', 'this', 'these'
        }
        
        # Text bereinigen und Wörter extrahieren
        words = re.findall(r'\b[a-zA-Z]{3,}\b', caption.lower())
        tags = [word for word in words if word not in stopwords]
        
        # Häufigkeit berücksichtigen aber Duplikate entfernen
        return list(dict.fromkeys(tags))[:10]
    
    def _analyze_image_context(self, caption: str) -> Dict[str, bool]:
        """Analysiert den Bildkontext aus der Caption"""
        caption_lower = caption.lower()
        
        return {
            "has_people": any(word in caption_lower for word in ["person", "people", "man", "woman", "child", "family"]),
            "indoor": any(word in caption_lower for word in ["room", "office", "kitchen", "indoor", "inside"]),
            "outdoor": any(word in caption_lower for word in ["outdoor", "outside", "landscape", "sky", "nature"]),
            "business_setting": any(word in caption_lower for word in ["office", "meeting", "business", "corporate", "professional"]),
            "technology": any(word in caption_lower for word in ["computer", "phone", "tech", "digital", "screen"]),
            "food": any(word in caption_lower for word in ["food", "eating", "kitchen", "restaurant", "meal"])
        }
    
    def _rank_tags_by_getty_relevance(self, tags: List[str]) -> List[str]:
        """Sortiert Tags nach Getty-Relevanz"""
        # Getty bevorzugt kommerzielle, professionelle und vielseitige Tags
        priority_keywords = {
            "business", "professional", "corporate", "lifestyle", "people",
            "success", "teamwork", "innovation", "modern", "technology"
        }
        
        def get_priority_score(tag):
            tag_lower = tag.lower()
            score = 0
            
            # Priorität für häufige Getty-Kategorien
            for priority in priority_keywords:
                if priority in tag_lower:
                    score += 10
            
            # Länge des Tags (mittlere Länge bevorzugt)
            if 5 <= len(tag) <= 15:
                score += 5
            
            # Vermeiden von zu spezifischen Tags
            if len(tag.split()) == 1:  # Einzelwörter bevorzugt
                score += 3
            
            return score
        
        return sorted(tags, key=get_priority_score, reverse=True)
    
    def _calculate_confidence_scores(self, tags: List[str]) -> Dict[str, float]:
        """Berechnet Konfidenz-Scores für Tags"""
        scores = {}
        for i, tag in enumerate(tags):
            # Score basierend auf Position und Relevanz
            base_score = 1.0 - (i * 0.05)  # Abnehmend nach Position
            
            # Bonus für häufige Getty-Tags
            if any(tag.lower() in category_tags for category_tags in self.common_getty_tags.values()):
                base_score += 0.2
            
            scores[tag] = min(base_score, 1.0)
        
        return scores

# Integration in deine bestehende App
def integrate_with_existing_app():
    """Beispiel für Integration in app.py"""
    integration_code = '''
# In app.py hinzufügen:
from getty_tag_engine import GettyTagEngine

# Globale Variable
getty_engine = GettyTagEngine()

def analyze_image_with_getty(image_path):
    """Erweiterte Bildanalyse mit Getty-konformen Tags"""
    try:
        if processor is None or model is None:
            return {"error": "Modell nicht geladen"}
        
        # BLIP Analyse (bestehender Code)
        image = Image.open(image_path).convert('RGB')
        inputs = processor(image, return_tensors="pt")
        
        with torch.no_grad():
            out = model.generate(**inputs, max_length=50, num_beams=5)
        
        caption = processor.decode(out[0], skip_special_tokens=True)
        
        # Getty-Tag-Generierung
        getty_result = getty_engine.get_tag_suggestions(caption)
        
        return {
            "caption": caption,
            "getty_tags": getty_result["getty_tags"],
            "confidence_scores": getty_result["confidence_scores"],
            "context": getty_result["context"],
            "raw_tags": getty_result["raw_tags"]
        }
        
    except Exception as e:
        return {"error": f"Analyse fehlgeschlagen: {e}"}
'''
    
    print("🔧 Integrationscode:")
    print(integration_code)

if __name__ == "__main__":
    # Demo
    engine = GettyTagEngine()
    
    # Test mit Beispiel-Caption
    test_caption = "A businessman in a suit talking on a smartphone in a modern office"
    result = engine.get_tag_suggestions(test_caption)
    
    print("🎯 Getty-Tag Vorschläge:")
    print(f"Original: {result['original_caption']}")
    print(f"Getty Tags: {result['getty_tags']}")
    print(f"Kontext: {result['context']}")