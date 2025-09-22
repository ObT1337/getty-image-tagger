#!/usr/bin/env python3
"""
Getty Database Cleaner
Bereinigt die Datenbank von Scraping-Artefakten und verbessert die Datenqualität
"""

from getty_scraper import GettyTagDatabase
import sqlite3
import json
import re

class GettyDatabaseCleaner:
    def __init__(self):
        self.db = GettyTagDatabase()
        self.artifacts_patterns = [
            r'Laden Sie authentische.*?zum Thema.*',
            r'Download premium.*?stock.*',
            r'Browse \d+.*?stock.*',
            r'Getty Images.*?offers.*',
            r'Find high.*?resolution.*',
            r'Choose from.*?premium.*',
            r'Wählen Sie aus.*?erstklassigen.*',
            r'Durchstöbern Sie.*?Stock.*',
            r'Finden Sie.*?hochauflösende.*',
            r'.*?Getty Images.*?bietet.*',
            r'.*?lizenzfreie.*?Stock.*?Fotos.*',
            r'.*?royalty.*?free.*?stock.*',
            r'.*?Entdecken Sie.*?Millionen.*',
            r'.*?Discover millions.*',
            r'.*?Stock-Fotografie.*?von Getty Images.*',
            r'.*?stock photography.*?from Getty Images.*'
        ]
        
    def clean_text(self, text: str) -> str:
        """Bereinigt Text von Scraping-Artefakten und extrahiert echte Bildbeschreibungen"""
        if not text:
            return text
            
        cleaned = text
        
        # AGGRESSIVERE BEREINIGUNG FÜR ECHTE BILDBESCHREIBUNGEN
        
        # 1. Extrahiere den eigentlichen Bildtitel/Beschreibung
        # Pattern: "Laden Sie authentische, [ECHTE BESCHREIBUNG] lizenzfreie Stock-Fotos..."
        auth_pattern = r'Laden Sie authentische[^,]*,\s*([^.]+?)\s+lizenzfreie'
        auth_match = re.search(auth_pattern, cleaned, re.IGNORECASE | re.DOTALL)
        
        if auth_match:
            # Extrahierte echte Beschreibung verwenden
            actual_description = auth_match.group(1).strip()
            cleaned = actual_description
        else:
            # Alternative Pattern für englische Texte
            download_pattern = r'Download premium[^.]*?([A-Z][^.]{10,80}?)(?:\s+stock|\s+photos|\s+images|\.| )'
            download_match = re.search(download_pattern, cleaned, re.DOTALL)
            
            if download_match:
                actual_description = download_match.group(1).strip()
                cleaned = actual_description
            else:
                # Fallback: Entferne bekannte Marketing-Phrasen
                cleaned = self._remove_marketing_text(cleaned)
        
        # 2. Weitere Bereinigung
        # Entferne Scraping-Artefakte
        for pattern in self.artifacts_patterns:
            cleaned = re.sub(pattern, '', cleaned, flags=re.IGNORECASE | re.DOTALL)
        
        # Entferne häufige Störungen
        cleaned = re.sub(r'\s*-\s*Getty Images.*$', '', cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r'\s*-\s*Stock-Fotografie.*$', '', cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r'\s*-\s*Lizenzfreie.*$', '', cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r'\s*-\s*Royalty.*Free.*$', '', cleaned, flags=re.IGNORECASE)
        
        # Entferne Getty-Marketing am Ende
        cleaned = re.sub(r'\s*Getty Images bietet.*$', '', cleaned, flags=re.IGNORECASE | re.DOTALL)
        cleaned = re.sub(r'\s*und Bilder herunter\..*$', '', cleaned, flags=re.IGNORECASE | re.DOTALL)
        cleaned = re.sub(r'\s*Stock-Fotos und Bilder.*$', '', cleaned, flags=re.IGNORECASE | re.DOTALL)
        cleaned = re.sub(r'\s*lizenzfreie Stock-Fotos.*$', '', cleaned, flags=re.IGNORECASE | re.DOTALL)
        
        # Entferne doppelte Leerzeichen und trimme
        cleaned = re.sub(r'\s+', ' ', cleaned).strip()
        
        # Entferne leere Klammern und Anführungszeichen
        cleaned = re.sub(r'\(\s*\)', '', cleaned)
        cleaned = re.sub(r'"\s*"', '', cleaned)
        cleaned = re.sub(r"'\s*'", '', cleaned)
        
        # Wenn zu kurz oder nur Stopwörter, versuche Titel-Extraktion
        if len(cleaned) < 10:
            cleaned = self._try_extract_from_title(text)
        
        return cleaned if cleaned and len(cleaned) > 3 else text  # Fallback zum Original
    
    def clean_keywords_list(self, keywords: list) -> list:
        """Bereinigt Keywords-Liste von irrelevanten Begriffen"""
        if not keywords:
            return keywords
            
        # Begriffe die entfernt werden sollen
        exclude_terms = {
            'getty images', 'getty', 'stock-fotografie', 'stock photography', 
            'lizenzfrei', 'royalty free', 'royalty-free', 'premium', 'authentic',
            'download', 'browse', 'choose', 'find', 'discover', 'laden sie',
            'wählen sie', 'durchstöbern sie', 'finden sie', 'entdecken sie',
            'high resolution', 'hochauflösend', 'millions', 'millionen',
            'offers', 'bietet', 'from', 'von', 'zum thema', 'stock fotos'
        }
        
        cleaned_keywords = []
        for keyword in keywords:
            if isinstance(keyword, str):
                keyword_lower = keyword.lower().strip()
                
                # Skip wenn es ein Ausschluss-Begriff ist
                if keyword_lower in exclude_terms:
                    continue
                
                # Skip wenn es Teil eines Scraping-Artefakts ist
                is_artifact = False
                for pattern in self.artifacts_patterns:
                    if re.search(pattern, keyword, flags=re.IGNORECASE):
                        is_artifact = True
                        break
                
                if not is_artifact and len(keyword.strip()) > 2:
                    cleaned_keywords.append(keyword.strip())
            else:
                cleaned_keywords.append(keyword)
        
        return cleaned_keywords
    
    def _remove_marketing_text(self, text: str) -> str:
        """Entfernt bekannte Marketing-Texte"""
        marketing_patterns = [
            r'Laden Sie.*?herunter\..*',
            r'Download.*?images\..*',
            r'Getty Images bietet.*',
            r'Browse \d+.*?stock.*',
            r'Choose from.*?premium.*',
            r'Find high.*?resolution.*',
            r'Wählen Sie aus.*?erstklassigen.*',
            r'Durchstöbern Sie.*?Stock.*',
            r'Finden Sie.*?hochauflösende.*'
        ]
        
        cleaned = text
        for pattern in marketing_patterns:
            cleaned = re.sub(pattern, '', cleaned, flags=re.IGNORECASE | re.DOTALL)
        
        return cleaned.strip()
    
    def _try_extract_from_title(self, original_text: str) -> str:
        """Versucht echte Beschreibung aus dem gesamten Text zu extrahieren"""
        # Suche nach Mustern wie "Titel - Stock-Fotografie"
        title_pattern = r'^([^-]+?)\s*-\s*Stock-(?:Fotografie|Grafiken|Video)'
        title_match = re.search(title_pattern, original_text, re.IGNORECASE)
        
        if title_match:
            return title_match.group(1).strip()
        
        # Fallback: Nimm ersten sinnvollen Satz
        sentences = re.split(r'[.!?]', original_text)
        for sentence in sentences:
            sentence = sentence.strip()
            if (len(sentence) > 10 and 
                not re.search(r'laden sie|download|getty|stock', sentence, re.IGNORECASE)):
                return sentence
        
        return original_text
    
    def analyze_database_quality(self):
        """Analysiert die Qualität der Datenbank vor der Bereinigung"""
        print("🔍 Analysiere Datenbank-Qualität...")
        
        with sqlite3.connect(self.db.db_path) as conn:
            cursor = conn.cursor()
            
            # Gesamtstatistiken
            cursor.execute("SELECT COUNT(*) FROM images")
            total_images = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM tags")
            total_tags = cursor.fetchone()[0]
            
            print(f"📊 Gesamte Bilder: {total_images}")
            print(f"📊 Gesamte Tags: {total_tags}")
            
            # Finde problematische Einträge
            cursor.execute("""
                SELECT id, title, description 
                FROM images 
                WHERE title LIKE '%Getty Images%' 
                   OR title LIKE '%Stock-Fotografie%'
                   OR title LIKE '%Laden Sie%'
                   OR description LIKE '%Getty Images%'
                   OR description LIKE '%authentische%zum Thema%'
                   OR description LIKE '%Download premium%'
                LIMIT 10
            """)
            
            problematic = cursor.fetchall()
            print(f"\n⚠️ Gefundene problematische Einträge: {len(problematic)}")
            
            for i, (img_id, title, desc) in enumerate(problematic[:5], 1):
                print(f"\n{i}. ID: {img_id}")
                print(f"   Titel: {title[:80]}...")
                if desc:
                    print(f"   Beschreibung: {desc[:80]}...")
    
    def clean_database(self, dry_run=True):
        """Bereinigt die Datenbank von Artefakten"""
        print(f"🧹 Starte Datenbank-Bereinigung ({'Testlauf' if dry_run else 'Live-Modus'})...")
        
        cleaned_count = 0
        total_processed = 0
        
        with sqlite3.connect(self.db.db_path) as conn:
            cursor = conn.cursor()
            
            # Alle Bilder durchgehen
            cursor.execute("SELECT id, title, description, keywords FROM images")
            all_images = cursor.fetchall()
            
            for img_id, title, description, keywords_json in all_images:
                total_processed += 1
                needs_update = False
                
                # Titel bereinigen
                clean_title = self.clean_text(title) if title else title
                if clean_title != title:
                    needs_update = True
                    if not dry_run:
                        cursor.execute("UPDATE images SET title = ? WHERE id = ?", (clean_title, img_id))
                
                # Beschreibung bereinigen
                clean_description = self.clean_text(description) if description else description
                if clean_description != description:
                    needs_update = True
                    if not dry_run:
                        cursor.execute("UPDATE images SET description = ? WHERE id = ?", (clean_description, img_id))
                
                # Keywords bereinigen
                if keywords_json:
                    try:
                        keywords = json.loads(keywords_json)
                        clean_keywords = self.clean_keywords_list(keywords)
                        
                        if clean_keywords != keywords:
                            needs_update = True
                            if not dry_run:
                                cursor.execute("UPDATE images SET keywords = ? WHERE id = ?", 
                                             (json.dumps(clean_keywords), img_id))
                    except json.JSONDecodeError:
                        pass
                
                if needs_update:
                    cleaned_count += 1
                    
                    if dry_run and cleaned_count <= 5:  # Zeige Beispiele im Testlauf
                        print(f"\n📝 Beispiel {cleaned_count}:")
                        print(f"   Original Titel: {title[:60]}...")
                        print(f"   Bereinigt Titel: {clean_title[:60]}...")
                        if description:
                            print(f"   Original Beschr.: {description[:60]}...")
                            print(f"   Bereinigt Beschr.: {clean_description[:60]}...")
                
                # Progress
                if total_processed % 50 == 0:
                    print(f"   Verarbeitet: {total_processed}/{len(all_images)} ({cleaned_count} bereinigt)")
            
            if not dry_run:
                conn.commit()
        
        print(f"\n✅ Bereinigung abgeschlossen!")
        print(f"   📊 Verarbeitet: {total_processed} Bilder")
        print(f"   🧹 Bereinigt: {cleaned_count} Einträge")
        
        if dry_run:
            print("\n💡 Das war ein Testlauf. Für echte Bereinigung verwende: clean_database(dry_run=False)")
    
    def optimize_database(self):
        """Optimiert die Datenbank nach der Bereinigung"""
        print("⚡ Optimiere Datenbank...")
        
        with sqlite3.connect(self.db.db_path) as conn:
            # Vacuum für Kompaktierung
            conn.execute("VACUUM")
            
            # Reindex für bessere Performance
            conn.execute("REINDEX")
        
        print("✅ Datenbank optimiert!")
    
    def create_quality_report(self):
        """Erstellt einen Qualitätsbericht nach der Bereinigung"""
        print("\n📋 Erstelle Qualitätsbericht...")
        
        with sqlite3.connect(self.db.db_path) as conn:
            cursor = conn.cursor()
            
            # Basis-Statistiken
            cursor.execute("SELECT COUNT(*) FROM images WHERE title IS NOT NULL AND title != ''")
            images_with_title = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM images WHERE description IS NOT NULL AND description != ''")
            images_with_description = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM images WHERE keywords IS NOT NULL AND keywords != '[]'")
            images_with_keywords = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM images")
            total_images = cursor.fetchone()[0]
            
            print(f"📊 Qualitätsbericht:")
            print(f"   🖼️ Gesamte Bilder: {total_images}")
            print(f"   📝 Mit Titel: {images_with_title} ({images_with_title/total_images*100:.1f}%)")
            print(f"   📄 Mit Beschreibung: {images_with_description} ({images_with_description/total_images*100:.1f}%)")
            print(f"   🏷️ Mit Keywords: {images_with_keywords} ({images_with_keywords/total_images*100:.1f}%)")
            
            # Durchschnittliche Keywords pro Bild
            cursor.execute("SELECT keywords FROM images WHERE keywords IS NOT NULL AND keywords != '[]'")
            all_keywords = cursor.fetchall()
            
            total_keywords = 0
            for (kw_json,) in all_keywords:
                try:
                    keywords = json.loads(kw_json)
                    total_keywords += len(keywords)
                except:
                    pass
            
            if images_with_keywords > 0:
                avg_keywords = total_keywords / images_with_keywords
                print(f"   📊 Durchschnitt Keywords pro Bild: {avg_keywords:.1f}")


def main():
    """Hauptfunktion für Datenbank-Bereinigung"""
    cleaner = GettyDatabaseCleaner()
    
    print("🧹 GETTY DATENBANK BEREINIGUNG")
    print("=" * 50)
    
    # 1. Qualitäts-Analyse
    cleaner.analyze_database_quality()
    
    print("\n" + "=" * 50)
    
    # 2. Testlauf der Bereinigung
    cleaner.clean_database(dry_run=True)
    
    print("\n" + "=" * 50)
    
    # Frage nach echter Bereinigung
    response = input("\n❓ Soll die echte Bereinigung durchgeführt werden? (y/N): ").lower()
    
    if response in ['y', 'yes', 'ja', 'j']:
        print("\n🚀 Starte echte Bereinigung...")
        cleaner.clean_database(dry_run=False)
        cleaner.optimize_database()
        cleaner.create_quality_report()
        print("\n✅ Datenbank erfolgreich bereinigt und optimiert!")
    else:
        print("\n📋 Bereinigung abgebrochen. Nur Testlauf durchgeführt.")


if __name__ == "__main__":
    main()