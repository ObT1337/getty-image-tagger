# Bilingual Getty Images Scraper Guide

## 🌍 Überblick

Die neuen bilingualen Scraper ermöglichen es, Keywords sowohl von der deutschen (gettyimages.de) als auch der englischen (gettyimages.com) Getty Images Seite zu sammeln. Dies erweitert die Tag-Sammlung erheblich und ermöglicht auch Sprach-Mappings.

## 📁 Neue Dateien

### 1. `bilingual_getty_scraper.py`
- **Zweck**: Scraped einzelne Bilder in beiden Sprachen
- **Features**: 
  - Automatische URL-Konvertierung zwischen deutsch/englisch
  - Sprachspezifische Keyword-Filterung
  - Language-Mapping zwischen deutschen und englischen Keywords
  - Speichert beide Sprachversionen in der Datenbank

### 2. `bilingual_keyword_hopper.py`
- **Zweck**: Springt zwischen deutschen und englischen Getty-Seiten
- **Features**:
  - Drei Hopping-Strategien (same language, switch language, bilingual deep dive)
  - Automatisches Sprachenwechseln
  - Sammelt Keywords aus beiden Sprachräumen
  - Erweiterte Statistiken mit Sprachverteilung

## 🚀 Verwendung

### Bilingual Scraper (Einzelbilder)

```bash
# Einzelnes Bild scrapen (beide Sprachen)
python bilingual_getty_scraper.py "https://www.gettyimages.de/detail/foto/business-meeting/123456"

# Mehrere URLs scrapen
python bilingual_getty_scraper.py "URL1" "URL2" "URL3"

# Mit Limit
python bilingual_getty_scraper.py "URL1" "URL2" --max 5
```

### Bilingual Keyword Hopper

```bash
# Standard-Hopping (40 Bilder sammeln)
python bilingual_keyword_hopper.py

# Mit spezifischer Start-URL
python bilingual_keyword_hopper.py "https://www.gettyimages.de/detail/foto/business/123456"

# Mit Limit (15 Bilder)
python bilingual_keyword_hopper.py "START_URL" 15
```

## 📊 Was wird gesammelt?

### Deutsche Seite (gettyimages.de)
- Deutsche Keywords und Beschreibungen
- Sprachspezifische Meta-Daten
- Deutsche Suchbegriffe

### Englische Seite (gettyimages.com) 
- Englische Keywords und Beschreibungen
- Internationale Meta-Daten
- Englische Suchbegriffe

### Language Mappings
- Automatische Zuordnung deutscher → englischer Keywords
- Beispiele:
  - `geschäftsbesprechung → business meeting`
  - `menschen → people`
  - `innenaufnahme → interior`

## 🔧 Konfiguration

### Hopping-Strategien
Die Gewichtung der Strategien kann in `bilingual_keyword_hopper.py` angepasst werden:

```python
self.strategy_weights = [0.4, 0.3, 0.3]  # stay, switch, bilingual
```

- **stay_same_language** (40%): Bleibt in derselben Sprache
- **switch_language** (30%): Wechselt zur anderen Sprache  
- **bilingual_deep_dive** (30%): Scraped beide Sprachen desselben Bildes

### URL-Konvertierung
Der Scraper kann automatisch zwischen den Sprachversionen konvertieren:

```
DE: https://www.gettyimages.de/detail/foto/image-name/123456
EN: https://www.gettyimages.com/detail/photo/image-name/123456
```

## 📈 Verbesserungen der Tag-Qualität

### Erweiterte Keyword-Basis
- **Vorher**: Nur deutsche ODER englische Keywords
- **Jetzt**: Deutsche UND englische Keywords + Mappings
- **Resultat**: ~2x mehr relevante Keywords pro Bild

### Getty Similarity Tagger Integration
Die neuen bilingualen Keywords werden automatisch in den Getty Similarity Tagger integriert:

- Erweiterte Tag-Basis für bessere Ähnlichkeitssuche
- Mehr präzise Konfidenz-Scores
- Bessere Empfehlungen für neue Bilder

## 🛠 Fix für result.html

Das ursprüngliche Jinja2-Problem wurde behoben:
- **Problem**: `confidence_scores` war eine Liste statt Dictionary
- **Lösung**: Konvertierung zu Dictionary mit Tag→Konfidenz-Mapping
- **Resultat**: Template funktioniert wieder korrekt

## 📊 Beispiel-Output

### Bilingual Scraper
```
🌍 Bilingual scraping erfolgreich:
   🇩🇪 Deutsche Keywords: 60
   🇬🇧 Englische Keywords: 58
   🌍 Gesamt Keywords: 85
   🔗 Sprach-Mappings: 45

🌐 Beispiel Sprach-Mappings:
   1. menschen → people
   2. geschäft → business
   3. teamarbeit → teamwork
   4. erfolg → success
```

### Bilingual Hopper
```
🦘 Hop #3 - Scraped: 2/20
🌍 Aktuelle Sprache: 🇬🇧 Englisch
🎲 Strategie: bilingual_deep_dive
🌍 Bilingual Deep Dive - scrape beide Sprachen...
✅ Bilingual Titel: Business meeting in modern office...
🇩🇪 Deutsche Keywords: 45
🇬🇧 Englische Keywords: 42
💾 ✅ Bilingual Bild #3 zur Datenbank hinzugefügt
```

## 💡 Tipps

1. **Start-URLs**: Verwende funktionierende URLs aus dem deutschen Scraper
2. **Rate Limiting**: Pausen zwischen Requests sind bereits eingebaut
3. **Fehlerbehandlung**: Bei Fehlern wechselt der Hopper automatisch die Sprache
4. **Datenbank**: Beide Sprachversionen werden separat gespeichert (`bilingual_de`, `bilingual_en`)
5. **Cache-freundlich**: Nutzt bestehende Caching-Mechanismen

## 🏃‍♂️ Schnellstart

```bash
# 1. Jinja2-Fix testen
cd /path/to/getty-image-tagger
python app.py
# → Upload ein Bild, sollte ohne Fehler funktionieren

# 2. Bilingual scraping testen  
python bilingual_getty_scraper.py "https://www.gettyimages.de/detail/illustration/otherworldly-landscape-lizenfreie-illustration/2230951777"

# 3. Bilingual hopping starten
python bilingual_keyword_hopper.py
```

Die erweiterten Scraper sammeln jetzt deutlich mehr Keywords aus beiden Sprachräumen und verbessern die Qualität des Getty Image Taggers erheblich! 🌍📸🏷️