#!/usr/bin/env python3
"""
Database Cleanup Script
Entfernt Mockup-Daten und zeigt echte Getty-Daten
"""

import sqlite3
from getty_scraper import GettyTagDatabase

def clean_mock_data():
    """Entfernt alle Mock/Test-Daten aus der Datenbank"""
    
    db = GettyTagDatabase()
    
    print("🧹 Database Cleanup")
    print("=" * 30)
    
    # Aktuelle Statistiken anzeigen
    stats_before = db.get_tag_statistics()
    print(f"📊 Vor der Bereinigung:")
    print(f"   🖼️ Bilder: {stats_before['total_images']}")
    print(f"   🏷️ Tags: {stats_before['total_tags']}")
    print(f"   🔤 Einzigartige Tags: {stats_before['unique_tags']}")
    
    try:
        with sqlite3.connect(db.db_path) as conn:
            cursor = conn.cursor()
            
            # Alle Bilder anzeigen um zu sehen was gelöscht werden soll
            cursor.execute("SELECT id, title FROM images LIMIT 10")
            images = cursor.fetchall()
            
            print(f"\n📋 Sample Bilder in DB:")
            for img_id, title in images:
                print(f"   • {img_id}: {title[:60]}...")
            
            # Mock-Daten identifizieren und entfernen
            print(f"\n🗑️ Entferne Mock-Daten...")
            
            # Mock-Bilder löschen (IDs die offensichtlich fake sind)
            mock_patterns = [
                'mock_%',
                'test_%',
                'sample_%',
                'demo_%',
                '%_mock_%',
                '%_test_%'
            ]
            
            total_deleted = 0
            for pattern in mock_patterns:
                cursor.execute("DELETE FROM images WHERE id LIKE ?", (pattern,))
                deleted = cursor.rowcount
                if deleted > 0:
                    print(f"   ✅ {deleted} Mock-Bilder entfernt (Pattern: {pattern})")
                    total_deleted += deleted
            
            # Verwaiste image_tags entfernen (Beziehungen ohne vorhandenes Bild)
            cursor.execute("""
                DELETE FROM image_tags 
                WHERE image_id NOT IN (SELECT id FROM images)
            """)
            orphaned_rel = cursor.rowcount
            if orphaned_rel > 0:
                print(f"   🔗 {orphaned_rel} verwaiste Tag-Beziehungen entfernt")
            
            # Tags ohne Beziehungen entfernen
            cursor.execute("""
                DELETE FROM tags 
                WHERE id NOT IN (SELECT DISTINCT tag_id FROM image_tags)
            """)
            orphaned_tags = cursor.rowcount
            if orphaned_tags > 0:
                print(f"   🏷️ {orphaned_tags} verwaiste Tags entfernt")
            
            # Leere oder ungültige Bilder entfernen
            cursor.execute("DELETE FROM images WHERE title IS NULL OR title = '' OR url IS NULL")
            empty_deleted = cursor.rowcount
            if empty_deleted > 0:
                print(f"   🗑️ {empty_deleted} leere Bilder entfernt")
            
            conn.commit()
            
        # Neue Statistiken
        stats_after = db.get_tag_statistics()
        print(f"\n✅ Bereinigung abgeschlossen!")
        print("=" * 30)
        print(f"📊 Nach der Bereinigung:")
        print(f"   🖼️ Bilder: {stats_after['total_images']} (Δ: {stats_after['total_images'] - stats_before['total_images']})")
        print(f"   🏷️ Tags: {stats_after['total_tags']} (Δ: {stats_after['total_tags'] - stats_before['total_tags']})")
        print(f"   🔤 Einzigartige Tags: {stats_after['unique_tags']} (Δ: {stats_after['unique_tags'] - stats_before['unique_tags']})")
        
        if stats_after['total_images'] > 0:
            print(f"\n🏆 Verbliebene echte Getty-Bilder:")
            with sqlite3.connect(db.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT id, title FROM images LIMIT 5")
                real_images = cursor.fetchall()
                
                for img_id, title in real_images:
                    print(f"   ✅ {img_id}: {title[:60]}...")
                    
                    # Tags für dieses Bild anzeigen (Join über image_tags)
                    cursor.execute(
                        """
                        SELECT t.tag_name 
                        FROM tags t 
                        JOIN image_tags it ON it.tag_id = t.id 
                        WHERE it.image_id = ? 
                        LIMIT 5
                        """,
                        (img_id,)
                    )
                    tags = [row[0] for row in cursor.fetchall()]
                    if tags:
                        print(f"      🏷️ Tags: {', '.join(tags)}")
        
        print(f"\n🎯 Datenbank bereit für Getty Keyword-Hopping!")
        
    except Exception as e:
        print(f"❌ Fehler bei der Bereinigung: {e}")

if __name__ == "__main__":
    clean_mock_data()