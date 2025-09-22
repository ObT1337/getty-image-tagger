#!/usr/bin/env python3
"""
Fix Tag Commas Script
Entfernt Kommas am Ende von Tags in der Datenbank
"""

import sqlite3
from getty_scraper import GettyTagDatabase

def fix_tag_commas():
    """Bereinigt Tags mit Kommas am Ende"""
    
    db = GettyTagDatabase()
    
    print("🔧 Fix Tag Commas")
    print("=" * 30)
    
    # Statistiken vor der Bereinigung
    stats_before = db.get_tag_statistics()
    print(f"📊 Vor der Bereinigung:")
    print(f"   🖼️ Bilder: {stats_before['total_images']}")
    print(f"   🏷️ Tags: {stats_before['total_tags']}")
    print(f"   🔤 Einzigartige Tags: {stats_before['unique_tags']}")
    
    try:
        with sqlite3.connect(db.db_path) as conn:
            cursor = conn.cursor()
            
            # Alle Tags mit Kommas finden
            cursor.execute("SELECT id, tag_name FROM tags WHERE tag_name LIKE '%,'")
            comma_tags = cursor.fetchall()
            
            print(f"\n🔍 Gefunden: {len(comma_tags)} Tags mit Kommas")
            
            if comma_tags:
                print("📋 Sample Tags mit Kommas:")
                for tag_id, tag_name in comma_tags[:10]:
                    print(f"   • '{tag_name}' -> '{tag_name.rstrip(',')}'")
                
                # Tags bereinigen
                fixed_count = 0
                merged_count = 0
                
                for tag_id, tag_name in comma_tags:
                    cleaned_tag = tag_name.rstrip(',').strip()
                    
                    if cleaned_tag != tag_name and cleaned_tag:  # Nur wenn sich was ändert
                        # Prüfen ob bereinigter Tag bereits existiert
                        cursor.execute("SELECT id, frequency FROM tags WHERE tag_name = ?", (cleaned_tag,))
                        existing = cursor.fetchone()
                        
                        if existing:
                            # Tag existiert bereits - Frequenzen zusammenführen
                            existing_id, existing_freq = existing
                            
                            # Aktuelle Frequenz holen
                            cursor.execute("SELECT frequency FROM tags WHERE id = ?", (tag_id,))
                            current_freq = cursor.fetchone()[0]
                            
                            # Frequenzen zusammenführen
                            new_freq = existing_freq + current_freq
                            cursor.execute("UPDATE tags SET frequency = ? WHERE id = ?", (new_freq, existing_id))
                            
                            # Alle image_tags Referenzen auf den bereinigten Tag umleiten (aber nur wenn nicht bereits vorhanden)
                            cursor.execute("""
                                INSERT OR IGNORE INTO image_tags (image_id, tag_id)
                                SELECT image_id, ? FROM image_tags WHERE tag_id = ?
                            """, (existing_id, tag_id))
                            
                            # Alte Referenzen löschen
                            cursor.execute("DELETE FROM image_tags WHERE tag_id = ?", (tag_id,))
                            
                            # Alten Tag löschen
                            cursor.execute("DELETE FROM tags WHERE id = ?", (tag_id,))
                            
                            merged_count += 1
                            print(f"   🔀 Merged '{tag_name}' -> '{cleaned_tag}' (freq: {current_freq} + {existing_freq} = {new_freq})")
                        
                        else:
                            # Tag existiert noch nicht - einfach umbenennen
                            cursor.execute("UPDATE tags SET tag_name = ? WHERE id = ?", (cleaned_tag, tag_id))
                            fixed_count += 1
                            print(f"   ✅ Fixed '{tag_name}' -> '{cleaned_tag}'")
                
                conn.commit()
                
                print(f"\n✅ Tag-Bereinigung abgeschlossen!")
                print(f"   🔧 {fixed_count} Tags bereinigt")
                print(f"   🔀 {merged_count} Tags zusammengeführt")
            else:
                print("✅ Keine Tags mit Kommas gefunden!")
            
            # Auch die keywords in der images Tabelle bereinigen (JSON-String)
            print(f"\n🔍 Bereinige keywords in images Tabelle...")
            cursor.execute("SELECT id, keywords FROM images")
            images_with_keywords = cursor.fetchall()
            
            import json
            
            cleaned_images = 0
            for img_id, keywords_json in images_with_keywords:
                if keywords_json:
                    try:
                        keywords = json.loads(keywords_json)
                        cleaned_keywords = [kw.rstrip(',').strip() for kw in keywords if kw.strip()]
                        
                        # Nur updaten wenn sich was geändert hat
                        if cleaned_keywords != keywords:
                            cursor.execute("UPDATE images SET keywords = ? WHERE id = ?", 
                                         (json.dumps(cleaned_keywords), img_id))
                            cleaned_images += 1
                            print(f"   ✅ Bereinigt keywords für Bild: {img_id}")
                    except json.JSONDecodeError:
                        print(f"   ⚠️ JSON-Fehler bei Bild {img_id}")
            
            if cleaned_images > 0:
                print(f"   🔧 {cleaned_images} Bilder-Keywords bereinigt")
                conn.commit()
            
        # Neue Statistiken
        stats_after = db.get_tag_statistics()
        print(f"\n📊 Nach der Bereinigung:")
        print(f"   🖼️ Bilder: {stats_after['total_images']}")
        print(f"   🏷️ Tags: {stats_after['total_tags']}")
        print(f"   🔤 Einzigartige Tags: {stats_after['unique_tags']} (Δ: {stats_after['unique_tags'] - stats_before['unique_tags']})")
        
        # Bereinigte Tags anzeigen
        print(f"\n🏆 Sample bereinigte Tags:")
        with sqlite3.connect(db.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT tag_name, frequency FROM tags ORDER BY frequency DESC LIMIT 10")
            top_tags = cursor.fetchall()
            
            for tag_name, freq in top_tags:
                print(f"   • '{tag_name}' ({freq}x)")
        
        print(f"\n🎯 Datenbank bereit für saubere Tags!")
        
    except Exception as e:
        print(f"❌ Fehler bei der Tag-Bereinigung: {e}")

if __name__ == "__main__":
    fix_tag_commas()