#!/usr/bin/env python3
"""
Smart Getty Similarity Tagger
Intelligenter Tag-Vorschlag basierend auf semantischer Ähnlichkeit und Bildinhalt
"""

from getty_scraper import GettyTagDatabase
import sqlite3
import json
from typing import List, Dict, Tuple, Set
from collections import Counter, defaultdict
import re
import math
import numpy as np
from difflib import SequenceMatcher

class SmartGettySimilarityTagger:
    def __init__(self):
        self.db = GettyTagDatabase()
        self.available_tags = self._load_available_tags()
        self.image_profiles = self._load_enhanced_image_profiles()
        self.tag_categories = self._analyze_tag_categories()
        self.semantic_groups = self._build_semantic_groups()
        
        print(f"🧠 Smart Getty Similarity Tagger initialisiert:")
        print(f"   📊 Verfügbare Tags: {len(self.available_tags)}")
        print(f"   🖼️ Referenz-Bilder: {len(self.image_profiles)}")
        print(f"   🗂️ Tag-Kategorien: {len(self.tag_categories)}")
        
    def _load_available_tags(self) -> Dict[str, Dict]:
        """Lädt alle verfügbaren Tags mit Metadaten"""
        tags_info = {}
        
        with sqlite3.connect(self.db.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT tag_name, frequency, 
                       COUNT(DISTINCT it.image_id) as image_count
                FROM tags t
                JOIN image_tags it ON t.id = it.tag_id
                GROUP BY t.id, tag_name, frequency
                ORDER BY frequency DESC
            """)
            
            for row in cursor.fetchall():
                tag_name, frequency, image_count = row
                tags_info[tag_name] = {
                    'frequency': frequency,
                    'image_count': image_count,
                    'rarity_score': 1.0 / (1.0 + math.log(frequency + 1))  # Seltene Tags bekommen höhere Scores
                }
        
        return tags_info
    
    def _load_enhanced_image_profiles(self) -> Dict[str, Dict]:
        """Lädt erweiterte Bild-Profile mit semantischer Analyse"""
        profiles = {}
        
        with sqlite3.connect(self.db.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT i.id, i.title, i.description, i.category, i.keywords,
                       GROUP_CONCAT(t.tag_name, '|') as tags
                FROM images i
                LEFT JOIN image_tags it ON i.id = it.image_id
                LEFT JOIN tags t ON it.tag_id = t.id
                WHERE i.keywords IS NOT NULL AND i.keywords != '[]'
                GROUP BY i.id
            """)
            
            for row in cursor.fetchall():
                img_id, title, description, category, keywords_json, tags_str = row
                
                # Keywords parsen
                keywords = []
                if keywords_json:
                    try:
                        keywords = json.loads(keywords_json)
                    except:
                        pass
                
                # Tags splitten
                tags = [t.strip() for t in tags_str.split('|') if t.strip()] if tags_str else []
                
                # Semantic features extrahieren
                all_text = f"{title or ''} {description or ''} {' '.join(keywords)}"
                
                # Verschiedene Feature-Typen
                profile = {
                    'title': title or '',
                    'description': description or '',
                    'category': category or '',
                    'keywords': keywords,
                    'tags': tags,
                    'full_text': all_text.lower(),
                    'semantic_features': self._extract_semantic_features(all_text),
                    'visual_concepts': self._extract_visual_concepts(all_text, tags),
                    'subject_matter': self._extract_subject_matter(all_text, tags),
                    'style_attributes': self._extract_style_attributes(all_text, tags),
                    'emotional_tone': self._extract_emotional_tone(all_text, tags)
                }
                
                profiles[img_id] = profile
        
        return profiles
    
    def _extract_semantic_features(self, text: str) -> Dict[str, float]:
        """Extrahiert semantische Features aus Text"""
        features = {}
        text = text.lower()
        
        # Kategorie-Keywords definieren
        categories = {
            'people': ['menschen', 'person', 'leute', 'people', 'human', 'man', 'woman', 'child', 'family', 'gruppe', 'team', 'crowd'],
            'business': ['geschäft', 'business', 'büro', 'office', 'meeting', 'besprechung', 'arbeit', 'work', 'corporate', 'professional'],
            'nature': ['natur', 'nature', 'landschaft', 'landscape', 'baum', 'tree', 'wald', 'forest', 'berg', 'mountain', 'wasser', 'water'],
            'technology': ['technologie', 'technology', 'computer', 'digital', 'smartphone', 'internet', 'innovation', 'modern'],
            'food': ['essen', 'food', 'küche', 'kitchen', 'kochen', 'cooking', 'restaurant', 'gesund', 'healthy'],
            'architecture': ['architektur', 'architecture', 'gebäude', 'building', 'haus', 'house', 'stadt', 'city', 'urban'],
            'lifestyle': ['lebensstil', 'lifestyle', 'freizeit', 'leisure', 'sport', 'fitness', 'reise', 'travel', 'hobby'],
            'art': ['kunst', 'art', 'kreativ', 'creative', 'design', 'künstlerisch', 'artistic', 'kultur', 'culture']
        }
        
        # Features für jede Kategorie berechnen
        for category, keywords in categories.items():
            score = sum(1 for keyword in keywords if keyword in text)
            if score > 0:
                features[category] = score / len(keywords)  # Normalisiert
        
        return features
    
    def _extract_visual_concepts(self, text: str, tags: List[str]) -> Set[str]:
        """Extrahiert visuelle Konzepte"""
        visual_concepts = set()
        
        # Farb-Begriffe
        colors = ['rot', 'red', 'blau', 'blue', 'grün', 'green', 'gelb', 'yellow', 'schwarz', 'black', 
                 'weiß', 'white', 'braun', 'brown', 'orange', 'rosa', 'pink', 'lila', 'purple']
        
        # Beleuchtungs-Begriffe  
        lighting = ['hell', 'bright', 'dunkel', 'dark', 'sonnig', 'sunny', 'schatten', 'shadow',
                   'licht', 'light', 'beleuchtung', 'lighting', 'natürlich', 'natural']
        
        # Komposition-Begriffe
        composition = ['porträt', 'portrait', 'nahaufnahme', 'closeup', 'weitwinkel', 'wide',
                      'von oben', 'overhead', 'seitlich', 'side', 'zentral', 'central']
        
        text_lower = text.lower()
        all_terms = colors + lighting + composition
        
        for term in all_terms:
            if term in text_lower:
                visual_concepts.add(term)
        
        # Auch aus Tags extrahieren
        for tag in tags:
            tag_lower = tag.lower()
            for term in all_terms:
                if term in tag_lower:
                    visual_concepts.add(term)
        
        return visual_concepts
    
    def _extract_subject_matter(self, text: str, tags: List[str]) -> Set[str]:
        """Extrahiert Haupt-Themen/Motive"""
        subjects = set()
        
        # Haupt-Themen kategorisiert
        subject_patterns = {
            'portrait': ['porträt', 'portrait', 'gesicht', 'face', 'kopf', 'head'],
            'group': ['gruppe', 'group', 'team', 'mehrere', 'multiple', 'zusammen', 'together'],
            'outdoor': ['draußen', 'outdoor', 'außen', 'outside', 'natur', 'nature', 'park'],
            'indoor': ['drinnen', 'indoor', 'innen', 'inside', 'raum', 'room', 'studio'],
            'action': ['aktion', 'action', 'bewegung', 'movement', 'sport', 'laufen', 'running'],
            'still': ['stilleben', 'still life', 'objekt', 'object', 'produkt', 'product'],
            'architecture': ['gebäude', 'building', 'architektur', 'architecture', 'haus', 'house'],
            'transport': ['auto', 'car', 'zug', 'train', 'flugzeug', 'plane', 'transport']
        }
        
        text_tags = text.lower() + ' ' + ' '.join(tags).lower()
        
        for subject, patterns in subject_patterns.items():
            if any(pattern in text_tags for pattern in patterns):
                subjects.add(subject)
        
        return subjects
    
    def _extract_style_attributes(self, text: str, tags: List[str]) -> Set[str]:
        """Extrahiert Stil-Attribute"""
        styles = set()
        
        style_patterns = {
            'professional': ['professionell', 'professional', 'business', 'formal'],
            'casual': ['lässig', 'casual', 'entspannt', 'relaxed', 'informal'],
            'artistic': ['künstlerisch', 'artistic', 'kreativ', 'creative', 'abstrakt', 'abstract'],
            'documentary': ['dokumentarisch', 'documentary', 'real', 'authentisch', 'authentic'],
            'commercial': ['kommerziell', 'commercial', 'werbung', 'advertising', 'marketing'],
            'lifestyle': ['lebensstil', 'lifestyle', 'alltag', 'everyday', 'leben', 'life']
        }
        
        text_tags = text.lower() + ' ' + ' '.join(tags).lower()
        
        for style, patterns in style_patterns.items():
            if any(pattern in text_tags for pattern in patterns):
                styles.add(style)
        
        return styles
    
    def _extract_emotional_tone(self, text: str, tags: List[str]) -> Set[str]:
        """Extrahiert emotionale Stimmung"""
        emotions = set()
        
        emotion_patterns = {
            'happy': ['glücklich', 'happy', 'fröhlich', 'cheerful', 'lächeln', 'smile', 'lachen', 'laugh'],
            'serious': ['ernst', 'serious', 'professionell', 'professional', 'konzentriert', 'focused'],
            'calm': ['ruhig', 'calm', 'entspannt', 'relaxed', 'friedlich', 'peaceful'],
            'energetic': ['energisch', 'energetic', 'aktiv', 'active', 'dynamisch', 'dynamic'],
            'elegant': ['elegant', 'elegant', 'stilvoll', 'stylish', 'nobel', 'classy'],
            'cozy': ['gemütlich', 'cozy', 'warm', 'einladend', 'inviting', 'comfortable']
        }
        
        text_tags = text.lower() + ' ' + ' '.join(tags).lower()
        
        for emotion, patterns in emotion_patterns.items():
            if any(pattern in text_tags for pattern in patterns):
                emotions.add(emotion)
        
        return emotions
    
    def _analyze_tag_categories(self) -> Dict[str, List[str]]:
        """Analysiert und kategorisiert alle verfügbaren Tags"""
        categories = defaultdict(list)
        
        for tag in self.available_tags.keys():
            tag_lower = tag.lower()
            
            # Kategorisierung basierend auf Begriffen
            if any(word in tag_lower for word in ['menschen', 'person', 'people', 'mann', 'frau', 'kind']):
                categories['people'].append(tag)
            elif any(word in tag_lower for word in ['geschäft', 'business', 'büro', 'office', 'meeting']):
                categories['business'].append(tag)
            elif any(word in tag_lower for word in ['natur', 'nature', 'landschaft', 'landscape', 'baum', 'wald']):
                categories['nature'].append(tag)
            elif any(word in tag_lower for word in ['technologie', 'technology', 'computer', 'digital']):
                categories['technology'].append(tag)
            elif any(word in tag_lower for word in ['essen', 'food', 'küche', 'kitchen']):
                categories['food'].append(tag)
            elif any(word in tag_lower for word in ['architektur', 'architecture', 'gebäude', 'building']):
                categories['architecture'].append(tag)
            elif any(word in tag_lower for word in ['sport', 'fitness', 'reise', 'travel']):
                categories['lifestyle'].append(tag)
            elif any(word in tag_lower for word in ['kunst', 'art', 'design', 'kreativ']):
                categories['art'].append(tag)
            else:
                categories['general'].append(tag)
        
        return dict(categories)
    
    def _build_semantic_groups(self) -> Dict[str, Set[str]]:
        """Erstellt semantische Gruppen ähnlicher Tags"""
        semantic_groups = {}
        
        # Vordefinierte semantische Gruppen
        predefined_groups = {
            'business_meeting': {'meeting', 'besprechung', 'geschäftsbesprechung', 'konferenz', 'teamwork', 'zusammenarbeit', 'diskussion'},
            'office_work': {'büro', 'office', 'arbeit', 'work', 'arbeitsplatz', 'workplace', 'desktop', 'computer'},
            'happy_people': {'glücklich', 'happy', 'lächeln', 'smile', 'fröhlich', 'cheerful', 'zufrieden', 'content'},
            'outdoor_nature': {'draußen', 'outdoor', 'natur', 'nature', 'landschaft', 'landscape', 'park', 'garten'},
            'professional_business': {'professionell', 'professional', 'business', 'corporate', 'formal', 'seriös'},
            'family_lifestyle': {'familie', 'family', 'lifestyle', 'lebensstil', 'alltag', 'zuhause', 'home'},
            'modern_technology': {'modern', 'technologie', 'technology', 'digital', 'innovation', 'zukunft', 'future'},
            'creative_art': {'kreativ', 'creative', 'kunst', 'art', 'design', 'künstlerisch', 'artistic'}
        }
        
        # Erweitere mit tatsächlich verfügbaren Tags
        for group_name, keywords in predefined_groups.items():
            matching_tags = set()
            for tag in self.available_tags.keys():
                tag_lower = tag.lower()
                if any(keyword in tag_lower for keyword in keywords):
                    matching_tags.add(tag)
            if matching_tags:
                semantic_groups[group_name] = matching_tags
        
        return semantic_groups
    
    def calculate_semantic_similarity(self, profile1: Dict, profile2: Dict) -> float:
        """Berechnet semantische Ähnlichkeit zwischen zwei Bild-Profilen"""
        similarity_scores = []
        
        # 1. Semantic Features Ähnlichkeit
        features1 = profile1.get('semantic_features', {})
        features2 = profile2.get('semantic_features', {})
        
        if features1 and features2:
            common_features = set(features1.keys()) & set(features2.keys())
            if common_features:
                feature_sim = sum(min(features1[f], features2[f]) for f in common_features) / len(common_features)
                similarity_scores.append(feature_sim * 0.3)  # 30% Gewichtung
        
        # 2. Visual Concepts Ähnlichkeit  
        visual1 = profile1.get('visual_concepts', set())
        visual2 = profile2.get('visual_concepts', set())
        
        if visual1 and visual2:
            visual_intersection = len(visual1 & visual2)
            visual_union = len(visual1 | visual2)
            if visual_union > 0:
                visual_sim = visual_intersection / visual_union
                similarity_scores.append(visual_sim * 0.2)  # 20% Gewichtung
        
        # 3. Subject Matter Ähnlichkeit
        subject1 = profile1.get('subject_matter', set())
        subject2 = profile2.get('subject_matter', set())
        
        if subject1 and subject2:
            subject_intersection = len(subject1 & subject2)
            if subject_intersection > 0:
                subject_sim = subject_intersection / max(len(subject1), len(subject2))
                similarity_scores.append(subject_sim * 0.25)  # 25% Gewichtung
        
        # 4. Style Attributes Ähnlichkeit
        style1 = profile1.get('style_attributes', set())
        style2 = profile2.get('style_attributes', set())
        
        if style1 and style2:
            style_intersection = len(style1 & style2)
            if style_intersection > 0:
                style_sim = style_intersection / max(len(style1), len(style2))
                similarity_scores.append(style_sim * 0.15)  # 15% Gewichtung
        
        # 5. Text Ähnlichkeit (Fallback) - erhöhte Gewichtung
        text_sim = self._calculate_text_similarity(profile1.get('full_text', ''), profile2.get('full_text', ''))
        similarity_scores.append(text_sim * 0.2)  # 20% Gewichtung
        
        return sum(similarity_scores) if similarity_scores else 0.0
    
    def _calculate_text_similarity(self, text1: str, text2: str) -> float:
        """Berechnet Text-Ähnlichkeit mit verbesserter Methodik"""
        if not text1 or not text2:
            return 0.0
        
        # Wörter extrahieren und normalisieren
        words1 = set(re.findall(r'\b[a-zA-ZäöüßÄÖÜ]{3,}\b', text1.lower()))
        words2 = set(re.findall(r'\b[a-zA-ZäöüßÄÖÜ]{3,}\b', text2.lower()))
        
        # Stopwords entfernen
        stopwords = {'der', 'die', 'das', 'und', 'oder', 'mit', 'von', 'zu', 'im', 'am', 'auf', 'für', 
                    'ein', 'eine', 'einer', 'stock', 'foto', 'bild', 'getty', 'images', 'lizenzfrei'}
        
        words1 = words1 - stopwords
        words2 = words2 - stopwords
        
        if not words1 or not words2:
            return 0.0
        
        # Jaccard + gewichtete Überschneidungen
        intersection = len(words1 & words2)
        union = len(words1 | words2)
        
        return intersection / union if union > 0 else 0.0
    
    def find_similar_images_smart(self, input_text: str, top_k: int = 10) -> List[Tuple[str, float, str]]:
        """Findet ähnliche Bilder mit verbesserter Semantik"""
        # Temporäres Profil für Input erstellen
        input_profile = {
            'full_text': input_text.lower(),
            'semantic_features': self._extract_semantic_features(input_text),
            'visual_concepts': self._extract_visual_concepts(input_text, []),
            'subject_matter': self._extract_subject_matter(input_text, []),
            'style_attributes': self._extract_style_attributes(input_text, []),
            'emotional_tone': self._extract_emotional_tone(input_text, [])
        }
        
        similarities = []
        
        for img_id, profile in self.image_profiles.items():
            similarity = self.calculate_semantic_similarity(input_profile, profile)
            
            if similarity > 0.05:  # Niedrigerer Mindest-Ähnlichkeits-Threshold
                similarities.append((img_id, similarity, profile['title']))
        
        # Nach Ähnlichkeit sortieren
        similarities.sort(key=lambda x: x[1], reverse=True)
        return similarities[:top_k]
    
    def suggest_smart_tags(self, input_text: str, max_tags: int = 12) -> List[Tuple[str, float]]:
        """Intelligente Tag-Vorschläge basierend auf semantischer Ähnlichkeit"""
        similar_images = self.find_similar_images_smart(input_text, top_k=15)
        
        if not similar_images:
            print("⚠️ Keine ähnlichen Bilder gefunden - verwende Fallback-System")
            return self._fallback_tag_suggestions(input_text, max_tags)
        
        print(f"🔍 {len(similar_images)} ähnliche Bilder gefunden")
        
        # Tag-Scoring mit verbesserter Logik
        tag_scores = defaultdict(float)
        tag_contexts = defaultdict(set)
        
        for img_id, similarity, img_title in similar_images:
            profile = self.image_profiles[img_id]
            
            # Tags aus ähnlichen Bildern sammeln
            for tag in profile['tags']:
                if tag in self.available_tags:
                    # Score basierend auf Ähnlichkeit und Tag-Seltenheit
                    base_score = similarity
                    rarity_bonus = self.available_tags[tag]['rarity_score']
                    context_bonus = 1.0
                    
                    # Bonus für Tags, die in semantisch ähnlichen Kontexten auftreten
                    input_features = self._extract_semantic_features(input_text)
                    profile_features = profile.get('semantic_features', {})
                    
                    for feature in input_features:
                        if feature in profile_features:
                            context_bonus += 0.2
                    
                    final_score = base_score * (1 + rarity_bonus) * context_bonus
                    tag_scores[tag] += final_score
                    tag_contexts[tag].add(img_title[:30])
        
        # Top Tags auswählen mit Diversität
        sorted_tags = sorted(tag_scores.items(), key=lambda x: x[1], reverse=True)
        
        # Diversität sicherstellen - nicht zu viele ähnliche Tags
        final_tags = []
        used_concepts = set()
        
        for tag, score in sorted_tags:
            if len(final_tags) >= max_tags:
                break
            
            # Prüfe auf Konzept-Diversität
            tag_lower = tag.lower()
            
            # Semantic group check
            current_concepts = set()
            for group_name, group_tags in self.semantic_groups.items():
                if tag in group_tags:
                    current_concepts.add(group_name)
            
            # Füge Tag hinzu, wenn es neue Konzepte bringt oder sehr relevant ist
            if not current_concepts & used_concepts or score > 0.5:
                final_tags.append((tag, score))
                used_concepts.update(current_concepts)
        
        # Scores normalisieren
        if final_tags:
            max_score = final_tags[0][1]
            final_tags = [(tag, min(1.0, score/max_score)) for tag, score in final_tags]
        
        return final_tags
    
    def _fallback_tag_suggestions(self, input_text: str, max_tags: int = 12) -> List[Tuple[str, float]]:
        """Fallback-System wenn keine ähnlichen Bilder gefunden werden"""
        fallback_tags = []
        
        # Extrahiere semantische Features
        input_features = self._extract_semantic_features(input_text)
        input_visual = self._extract_visual_concepts(input_text, [])
        input_subjects = self._extract_subject_matter(input_text, [])
        input_styles = self._extract_style_attributes(input_text, [])
        
        # Kategorien-basierte Tags
        category_tags = {
            'people': ['menschen', 'person', 'erwachsener', 'leute', 'portrait'],
            'business': ['geschäft', 'professionell', 'arbeit', 'büro', 'meeting'],
            'nature': ['landschaft', 'natur', 'outdoor', 'baum', 'wasser', 'berg'],
            'technology': ['modern', 'technologie', 'digital', 'innovation'],
            'food': ['essen', 'küche', 'gesund', 'restaurant', 'kochen'],
            'architecture': ['gebäude', 'architektur', 'stadt', 'urban', 'haus'],
            'lifestyle': ['lebensstil', 'freizeit', 'familie', 'glücklich'],
            'art': ['kreativ', 'kunst', 'design', 'farbe']
        }
        
        # Basierend auf erkannten Features Tags vorschlagen
        for feature, score in input_features.items():
            if feature in category_tags:
                for tag in category_tags[feature][:3]:  # Top 3 pro Kategorie
                    if tag in self.available_tags:
                        fallback_tags.append((tag, score * 0.8))  # Reduzierte Konfidenz
        
        # Visuelle Konzepte hinzufügen
        for concept in input_visual:
            if concept in self.available_tags:
                fallback_tags.append((concept, 0.6))
        
        # Subject Matter hinzufügen
        subject_map = {
            'portrait': ['portrait', 'gesicht', 'kopf'],
            'group': ['gruppe', 'team', 'mehrere'],
            'outdoor': ['außen', 'outdoor', 'natur'],
            'indoor': ['innen', 'indoor', 'raum'],
            'action': ['aktion', 'bewegung', 'sport'],
            'architecture': ['architektur', 'gebäude']
        }
        
        for subject in input_subjects:
            if subject in subject_map:
                for tag in subject_map[subject]:
                    if tag in self.available_tags:
                        fallback_tags.append((tag, 0.5))
        
        # Allgemeine Tags basierend auf Text-Schlüsselwörtern
        text_lower = input_text.lower()
        keyword_tags = {
            'woman': ['weibliche person', 'frauen', 'erwachsener'],
            'man': ['männliche person', 'männer', 'erwachsener'], 
            'water': ['wasser', 'see', 'fluss'],
            'boat': ['boot', 'schiff', 'transport'],
            'rock': ['fels', 'stein', 'natur'],
            'background': ['hintergrund'],
            'office': ['büro', 'arbeitsplatz'],
            'meeting': ['besprechung', 'konferenz'],
            'business': ['geschäft', 'professionell'],
            'family': ['familie', 'eltern', 'kinder'],
            'happy': ['glücklich', 'fröhlich'],
            'food': ['essen', 'nahrung'],
            'cooking': ['kochen', 'zubereitung'],
            'nature': ['natur', 'landschaft'],
            'mountain': ['berg', 'hügel'],
            'city': ['stadt', 'urban'],
            'technology': ['technologie', 'modern']
        }
        
        for keyword, tags in keyword_tags.items():
            if keyword in text_lower:
                for tag in tags[:2]:  # Max 2 pro Keyword
                    if tag in self.available_tags:
                        fallback_tags.append((tag, 0.4))
        
        # Duplikate entfernen und nach Score sortieren
        unique_tags = {}
        for tag, score in fallback_tags:
            if tag not in unique_tags or unique_tags[tag] < score:
                unique_tags[tag] = score
        
        sorted_fallback = sorted(unique_tags.items(), key=lambda x: x[1], reverse=True)
        
        # Scores normalisieren
        if sorted_fallback:
            max_score = sorted_fallback[0][1]
            sorted_fallback = [(tag, min(1.0, score/max_score * 0.7)) for tag, score in sorted_fallback]  # Max 0.7 für Fallback
        
        final_fallback = sorted_fallback[:max_tags]
        
        if final_fallback:
            print(f"🆘 {len(final_fallback)} Fallback-Tags vorgeschlagen")
        
        return final_fallback
    
    def tag_new_image_smart(self, title: str, description: str = "", max_tags: int = 12) -> Dict:
        """Intelligentes Tagging für neue Bilder"""
        input_text = f"{title} {description}".strip()
        
        print(f"🖼️ Smart Tagging Bild: '{title[:50]}...'")
        print(f"📝 Input: '{input_text[:100]}...'")
        
        # Smart Tags vorschlagen
        suggested_tags = self.suggest_smart_tags(input_text, max_tags)
        
        if not suggested_tags:
            return {
                'input_text': input_text,
                'suggested_tags': [],
                'similar_images': [],
                'message': 'Keine passenden Tags gefunden'
            }
        
        # Ähnliche Bilder für Transparenz
        similar_images = self.find_similar_images_smart(input_text, top_k=4)
        
        result = {
            'input_text': input_text,
            'suggested_tags': suggested_tags,
            'similar_images': similar_images,
            'message': f'{len(suggested_tags)} intelligente Getty-Tags vorgeschlagen'
        }
        
        # Ergebnisse anzeigen
        print(f"🏷️ Vorgeschlagene Tags ({len(suggested_tags)}):")
        for i, (tag, score) in enumerate(suggested_tags, 1):
            print(f"    {i:2}. '{tag}' (Konfidenz: {score:.2f})")
        
        print(f"🔗 Basierend auf ähnlichen Bildern:")
        for img_id, similarity, img_title in similar_images:
            print(f"   • {similarity:.2f}: {img_title[:40]}...")
        
        return result


def main():
    """Hauptfunktion für Smart Similarity Tagger"""
    tagger = SmartGettySimilarityTagger()
    
    # Demo mit verschiedenen Test-Fällen
    test_cases = [
        {
            'title': 'Business team meeting in modern office',
            'description': 'Professional businesspeople discussing strategy in conference room with laptops'
        },
        {
            'title': 'Happy family with children playing in park',
            'description': 'Smiling parents and kids enjoying outdoor activities on sunny day'
        },
        {
            'title': 'Chef preparing healthy food in restaurant kitchen',
            'description': 'Professional cook cutting fresh vegetables for organic meal'
        },
        {
            'title': 'Mountain landscape at golden hour sunset',
            'description': 'Scenic nature view with dramatic sky and reflection in lake water'
        },
        {
            'title': 'Young woman using smartphone in modern city',
            'description': 'Millennial person with mobile device walking through urban downtown area'
        }
    ]
    
    print("\n🧠 SMART GETTY SIMILARITY TAGGER - DEMO")
    print("=" * 70)
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n🧪 Test {i}/{len(test_cases)}")
        print("-" * 50)
        
        result = tagger.tag_new_image_smart(
            test_case['title'], 
            test_case['description'],
            max_tags=10
        )
        
        print()


if __name__ == "__main__":
    main()