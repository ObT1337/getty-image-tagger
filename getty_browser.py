#!/usr/bin/env python3
"""
Getty Tags Browser
Durchsucht und analysiert die Getty-Tags-Datenbank
"""

import sqlite3
import json
from typing import List, Dict, Tuple
import argparse
from collections import Counter

class GettyBrowser:
    def __init__(self, db_path: str = "getty_tags.db"):
        self.db_path = db_path
    
    def get_database_stats(self) -> Dict:
        """Gibt Statistiken über die Datenbank zurück"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Anzahl Bilder
        cursor.execute("SELECT COUNT(*) FROM images")
        image_count = cursor.fetchone()[0]
        
        # Anzahl einzigartige Tags
        cursor.execute("SELECT COUNT(*) FROM tags")
        tag_count = cursor.fetchone()[0]
        
        # Häufigste Kategorien
        cursor.execute("SELECT category, COUNT(*) FROM images GROUP BY category ORDER BY COUNT(*) DESC LIMIT 5")
        categories = cursor.fetchall()
        
        # Durchschnittliche Tags pro Bild
        cursor.execute("SELECT AVG(tag_count) FROM (SELECT COUNT(*) as tag_count FROM image_tags GROUP BY image_id)")
        avg_tags = cursor.fetchone()[0] or 0
        
        conn.close()
        
        return {
            "total_images": image_count,
            "total_tags": tag_count,
            "top_categories": categories,
            "avg_tags_per_image": round(avg_tags, 2)
        }
    
    def search_tags(self, query: str, limit: int = 50) -> List[Tuple]:
        """Sucht nach Tags basierend auf Query"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT tag_name, frequency, category
            FROM tags 
            WHERE tag_name LIKE ? 
            ORDER BY frequency DESC 
            LIMIT ?
        """, (f"%{query}%", limit))
        
        results = cursor.fetchall()
        conn.close()
        return results
    
    def get_popular_tags(self, category: str = None, limit: int = 50) -> List[Tuple]:
        """Gibt die beliebtesten Tags zurück, optional nach Kategorie gefiltert"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if category:
            cursor.execute("""
                SELECT t.tag_name, t.frequency, t.category
                FROM tags t
                WHERE t.category = ?
                ORDER BY t.frequency DESC
                LIMIT ?
            """, (category, limit))
        else:
            cursor.execute("""
                SELECT tag_name, frequency, category
                FROM tags 
                ORDER BY frequency DESC 
                LIMIT ?
            """, (limit,))
        
        results = cursor.fetchall()
        conn.close()
        return results
    
    def get_similar_images(self, image_id: str, limit: int = 10) -> List[Dict]:
        """Findet ähnliche Bilder basierend auf gemeinsamen Tags"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Tags des Referenzbilds abrufen
        cursor.execute("""
            SELECT t.tag_name 
            FROM tags t
            JOIN image_tags it ON t.id = it.tag_id
            WHERE it.image_id = ?
        """, (image_id,))
        
        ref_tags = [row[0] for row in cursor.fetchall()]
        
        if not ref_tags:
            return []
        
        # Ähnliche Bilder finden
        placeholders = ','.join(['?' for _ in ref_tags])
        cursor.execute(f"""
            SELECT i.id, i.title, i.description, 
                   COUNT(*) as common_tags,
                   GROUP_CONCAT(t.tag_name) as matching_tags
            FROM images i
            JOIN image_tags it ON i.id = it.image_id
            JOIN tags t ON it.tag_id = t.id
            WHERE t.tag_name IN ({placeholders}) AND i.id != ?
            GROUP BY i.id
            ORDER BY common_tags DESC
            LIMIT ?
        """, ref_tags + [image_id, limit])
        
        results = []
        for row in cursor.fetchall():
            results.append({
                "id": row[0],
                "title": row[1],
                "description": row[2],
                "common_tags_count": row[3],
                "matching_tags": row[4].split(',') if row[4] else []
            })
        
        conn.close()
        return results
    
    def analyze_tag_patterns(self) -> Dict:
        """Analysiert Muster in den Tags"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Häufigste Wörter in Tags
        cursor.execute("SELECT tag_name FROM tags")
        all_tags = [row[0] for row in cursor.fetchall()]
        
        # Wörter zählen
        word_counter = Counter()
        for tag in all_tags:
            words = tag.lower().split()
            word_counter.update(words)
        
        # Tag-Längen analysieren
        tag_lengths = [len(tag) for tag in all_tags]
        avg_length = sum(tag_lengths) / len(tag_lengths) if tag_lengths else 0
        
        # Zusammengesetzte Tags (mit Leerzeichen)
        compound_tags = [tag for tag in all_tags if ' ' in tag]
        
        conn.close()
        
        return {
            "most_common_words": word_counter.most_common(20),
            "average_tag_length": round(avg_length, 2),
            "compound_tags_count": len(compound_tags),
            "compound_tags_examples": compound_tags[:10]
        }
    
    def export_tags_list(self, filename: str = "getty_tags_export.txt"):
        """Exportiert alle Tags in eine Textdatei"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT tag_name, frequency FROM tags ORDER BY frequency DESC")
        tags = cursor.fetchall()
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write("# Getty Tags Export\n")
            f.write(f"# Total: {len(tags)} Tags\n\n")
            
            for tag, freq in tags:
                f.write(f"{tag} ({freq}x)\n")
        
        conn.close()
        print(f"✅ {len(tags)} Tags nach '{filename}' exportiert")
    
    def get_recommendations(self, input_tags: List[str], limit: int = 15) -> List[str]:
        """Gibt Tag-Empfehlungen basierend auf Eingabe-Tags"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Bilder mit ähnlichen Tags finden
        placeholders = ','.join(['?' for _ in input_tags])
        cursor.execute(f"""
            SELECT DISTINCT t2.tag_name, t2.frequency
            FROM tags t1
            JOIN image_tags it1 ON t1.id = it1.tag_id
            JOIN image_tags it2 ON it1.image_id = it2.image_id
            JOIN tags t2 ON it2.tag_id = t2.id
            WHERE t1.tag_name IN ({placeholders}) 
            AND t2.tag_name NOT IN ({placeholders})
            ORDER BY t2.frequency DESC
            LIMIT ?
        """, input_tags + input_tags + [limit])
        
        recommendations = [row[0] for row in cursor.fetchall()]
        conn.close()
        return recommendations

def main():
    parser = argparse.ArgumentParser(description="Getty Tags Datenbank Browser")
    parser.add_argument('--stats', action='store_true', help='Zeigt Datenbankstatistiken')
    parser.add_argument('--search', type=str, help='Sucht nach Tags')
    parser.add_argument('--popular', action='store_true', help='Zeigt beliebteste Tags')
    parser.add_argument('--category', type=str, help='Filtert nach Kategorie')
    parser.add_argument('--analyze', action='store_true', help='Analysiert Tag-Muster')
    parser.add_argument('--export', type=str, nargs='?', const='getty_tags_export.txt', 
                        help='Exportiert Tags in Datei')
    parser.add_argument('--recommend', type=str, nargs='+', 
                        help='Gibt Empfehlungen für Tags')
    parser.add_argument('--limit', type=int, default=20, help='Anzahl Ergebnisse')
    
    args = parser.parse_args()
    
    browser = GettyBrowser()
    
    if args.stats:
        print("📊 Getty-Datenbank Statistiken:")
        print("=" * 50)
        stats = browser.get_database_stats()
        print(f"Bilder gesamt: {stats['total_images']}")
        print(f"Einzigartige Tags: {stats['total_tags']}")
        print(f"Durchschnittliche Tags pro Bild: {stats['avg_tags_per_image']}")
        print("\nTop Kategorien:")
        for cat, count in stats['top_categories']:
            print(f"  • {cat}: {count} Bilder")
    
    elif args.search:
        print(f"🔍 Suche nach: '{args.search}'")
        print("=" * 50)
        results = browser.search_tags(args.search, args.limit)
        if results:
            for tag, freq, category in results:
                print(f"  • {tag} ({freq}x) - {category}")
        else:
            print("Keine Ergebnisse gefunden.")
    
    elif args.popular:
        print("⭐ Beliebteste Tags:")
        if args.category:
            print(f"Kategorie: {args.category}")
        print("=" * 50)
        results = browser.get_popular_tags(args.category, args.limit)
        for i, (tag, freq, category) in enumerate(results, 1):
            print(f"{i:2}. {tag} ({freq}x) - {category}")
    
    elif args.analyze:
        print("📈 Tag-Muster Analyse:")
        print("=" * 50)
        analysis = browser.analyze_tag_patterns()
        
        print("Häufigste Wörter:")
        for word, count in analysis['most_common_words'][:10]:
            print(f"  • {word}: {count}x")
        
        print(f"\nDurchschnittliche Tag-Länge: {analysis['average_tag_length']} Zeichen")
        print(f"Zusammengesetzte Tags: {analysis['compound_tags_count']}")
        
        print("\nBeispiele zusammengesetzter Tags:")
        for tag in analysis['compound_tags_examples']:
            print(f"  • {tag}")
    
    elif args.export:
        browser.export_tags_list(args.export)
    
    elif args.recommend:
        print(f"💡 Empfehlungen für: {', '.join(args.recommend)}")
        print("=" * 50)
        recommendations = browser.get_recommendations(args.recommend, args.limit)
        if recommendations:
            for i, tag in enumerate(recommendations, 1):
                print(f"{i:2}. {tag}")
        else:
            print("Keine Empfehlungen gefunden.")
    
    else:
        # Standardansicht: Übersicht
        print("🎯 Getty Tags Browser")
        print("=" * 50)
        stats = browser.get_database_stats()
        print(f"📸 {stats['total_images']} Bilder | 🏷️ {stats['total_tags']} Tags")
        print("\nVerwendung:")
        print("  python getty_browser.py --stats          # Statistiken anzeigen")
        print("  python getty_browser.py --search BEGRIFF # Tags suchen")
        print("  python getty_browser.py --popular        # Beliebteste Tags")
        print("  python getty_browser.py --analyze        # Tag-Analyse")
        print("  python getty_browser.py --export         # Tags exportieren")
        print("  python getty_browser.py --recommend TAG  # Empfehlungen")

if __name__ == "__main__":
    main()