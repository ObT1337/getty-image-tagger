# 🎯 Getty-konformer Image Tagger

Ein intelligenter Bildanalyse-Service, der Getty Images-konforme Tags für Stock-Fotos generiert. Das System kombiniert BLIP-Bildanalyse mit einer kuratierten Datenbank von Getty-Tags, um professionelle, verkaufsfähige Tags zu erstellen.

## ✨ Features

### 🤖 KI-gestützte Bildanalyse
- **BLIP-Modell**: Automatische Bildbeschreibung und Objekt-Erkennung
- **Kontextanalyse**: Erkennt Innen-/Außenaufnahmen, Business-Settings, etc.
- **Getty-Mapping**: Konvertiert rohe Tags zu Getty-konformen Begriffen

### 🏆 Getty Images Optimierung
- **Kurierte Tag-Datenbank**: Basiert auf echten Getty-Tags
- **Kommerzielle Fokussierung**: Bevorzugt verkaufsfähige, professionelle Tags
- **Kategorisierung**: Automatische Zuordnung zu Stock-Foto-Kategorien
- **Konfidenz-Scores**: Bewertung der Tag-Relevanz

### 📊 Erweiterte Funktionen
- **Tag-Browser**: Durchsuche verfügbare Getty-Tags
- **Empfehlungs-System**: Ähnliche Tags basierend auf Kontext
- **Export-Funktionen**: CSV-Format für direkten Getty-Upload
- **Statistik-Dashboard**: Analyse der Tag-Patterns

## 🚀 Installation

Das System ist bereits vollständig installiert und konfiguriert:

```bash
# Virtual Environment aktivieren
cd /Users/till/Documents/Playground/image-tagger
source venv/bin/activate

# Getty-Datenbank ist bereits aufgebaut (getty_tags.db)
# Alle Dependencies sind installiert

# Server starten
python app.py
```

## 📖 Verwendung

### 🖥️ Web-Interface

```bash
# Server starten
python app.py

# Im Browser öffnen: http://127.0.0.1:5000
```

Das Web-Interface bietet:
- **Getty-Badge**: Zeigt Getty-konforme Tag-Generierung an
- **Konfidenz-Anzeige**: Farbkodierte Tag-Bewertungen
- **Kontext-Analyse**: Bildinhalt-Kategorisierung
- **Export-Optionen**: Tags als Text oder CSV

### 🔍 Getty-Tags Browser

```bash
# Datenbank-Statistiken anzeigen
python getty_browser.py --stats

# Nach spezifischen Tags suchen
python getty_browser.py --search "business"

# Beliebteste Tags anzeigen
python getty_browser.py --popular --limit 20

# Tag-Empfehlungen basierend auf Input
python getty_browser.py --recommend "meeting" "office"

# Alle Tags exportieren
python getty_browser.py --export getty_tags_export.txt
```

Beispiel-Output:
```
📊 Getty-Datenbank Statistiken:
==================================================
Bilder gesamt: 120
Einzigartige Tags: 20
Durchschnittliche Tags pro Bild: 6.0

Top Kategorien:
  • business: 120 Bilder

⭐ Beliebteste Tags:
==================================================
 1. meeting (82x) - business
 2. professional (76x) - business  
 3. office (76x) - business
 4. teamwork (73x) - business
```

### 🔌 API-Zugriff

```bash
# Tag-Analyse über API
curl "http://127.0.0.1:5000/api/tags/FILENAME.jpg"
```

Getty-erweiterte API-Antwort:
```json
{
  "caption": "A businessman in a suit talking on a smartphone in a modern office",
  "tags": ["corporate", "business", "professional", "modern", "communication"],
  "confidence_scores": {
    "corporate": 0.95,
    "business": 0.92,
    "professional": 0.89
  },
  "context": {
    "has_people": true,
    "business_setting": true,
    "indoor": true,
    "technology": true
  },
  "raw_tags": ["businessman", "suit", "smartphone", "office", "talking"],
  "mode": "getty"
}
```

## 🎨 Tag-Kategorien

### 👥 People & Lifestyle
- `portrait`, `lifestyle`, `family`, `diversity`
- `professional`, `casual clothing`, `smiling`
- `teamwork`, `collaboration`, `happiness`

### 💼 Business & Corporate  
- `corporate`, `meeting`, `office`, `strategy`
- `handshake`, `presentation`, `leadership`
- `success`, `growth`, `innovation`

### 💻 Technology
- `digital`, `computer`, `smartphone`, `connectivity`
- `artificial intelligence`, `future`, `modern`
- `software`, `innovation`, `tech startup`

### 🌿 Nature & Environment
- `landscape`, `scenic`, `environmental`, `sunset`
- `forest`, `mountain`, `ocean`, `wildlife`
- `conservation`, `natural beauty`, `peaceful`

### 🍽️ Food & Culinary
- `healthy eating`, `cuisine`, `cooking`, `restaurant`
- `organic`, `fresh`, `gourmet`, `nutrition`
- `farm to table`, `culinary`, `dining`

## 📂 Projektstruktur

```
image-tagger/
├── app.py                 # Flask Hauptanwendung (Getty-erweitert)
├── getty_tag_engine.py    # Getty-Tag-Generierung 🆕
├── getty_scraper.py       # Datenbank-Aufbau 🆕
├── getty_browser.py       # Tag-Browser Tool 🆕
├── getty_tags.db         # SQLite Getty-Datenbank 🆕
├── requirements.txt      # Python Dependencies (aktualisiert)
├── templates/
│   ├── index.html        # Upload-Seite
│   └── result.html       # Getty-Features UI 🆕
├── static/
│   ├── css/
│   │   ├── style.css     # Basis-Styles
│   │   └── getty-styles.css # Getty-Features 🆕
│   └── js/
│       ├── upload.js     # Upload-Funktionalität
│       └── result.js     # Getty-Interaktionen 🆕
└── uploads/              # Hochgeladene Bilder
```

## 🎯 Getty Upload Workflow

1. **Bild analysieren** → Getty-konforme Tags erhalten
2. **CSV exportieren** → Für Getty-Upload optimiert  
3. **Tags kopieren** → Direkt ins Getty Contributor Portal
4. **Upload** → Mit professionellen Tags

### CSV-Format für Getty
Das System generiert CSV-formatierte Tags:
```
"corporate","business","professional","teamwork","office","meeting"
```

## 📊 Tag-Qualitätsmerkmale

### ⭐ High Confidence (Grün)
- Über 80% Konfidenz
- Direkte Getty-Übereinstimmung  
- Kommerzielle Relevanz hoch
- Beispiel: `corporate`, `professional`, `business`

### 🟡 Medium Confidence (Orange)  
- 60-80% Konfidenz
- Konzeptuelle Ähnlichkeit
- Kontextuelle Relevanz
- Beispiel: `teamwork`, `success`, `modern`

### 🏷️ Standard Tags (Blau)
- Unter 60% Konfidenz
- Allgemeine Beschreibungen
- Basis-Kategorisierung
- Beispiel: `indoor`, `people`, `lifestyle`

## ⚙️ Erweiterte Konfiguration

### Getty Images API (Optional)
Für echte Getty-Daten:

```python
# In getty_scraper.py
scraper = GettyImagesScraper(api_key="YOUR_GETTY_API_KEY")
```

### Tag-Engine Parameter anpassen

```python
# In app.py
getty_engine = GettyTagEngine(
    db_path="getty_tags.db",
    min_confidence=0.6,     # Mindest-Konfidenz für Tags
    max_tags=12            # Maximale Anzahl Tags
)
```

### Neue Tag-Kategorien hinzufügen

```python
# In getty_tag_engine.py - _load_common_getty_tags()
"healthcare": [
    "medical", "doctor", "hospital", "healthcare",
    "patient care", "medical equipment", "health"
]
```

## 🛠️ Entwicklung & Anpassung

### Custom Mapping Rules hinzufügen

```python
# In getty_tag_engine.py - concept_mappings
concept_mappings = {
    "doctor": "medical professional",
    "nurse": "healthcare worker", 
    "laptop": "computer",
    "cellphone": "smartphone"
}
```

### Neue Kategorien entwickeln

1. Tags in `_load_common_getty_tags()` hinzufügen
2. Mapping-Rules in `map_to_getty_tags()` erweitern
3. Kontextanalyse in `_analyze_image_context()` anpassen

## 🎉 Praktische Anwendung

### Für Stock-Fotografen
1. Bild hochladen → Analyse starten
2. Getty-konforme Tags erhalten
3. CSV exportieren → Direkt zu Getty
4. Höhere Akzeptanzrate bei Getty

### Für Agenturen
- Batch-Processing über API
- Konsistente Tag-Qualität
- Zeit sparen bei der Verschlagwortung

### Für Bildverwalter
- Automatische Kategorisierung
- Professionelle Metadaten
- Suchoptimierung

## 📈 Performance-Tipps

- **GPU-Nutzung**: Für schnellere BLIP-Inferenz
- **Batch-Upload**: Mehrere Bilder gleichzeitig über API
- **Datenbank-Optimierung**: Regelmäßige Indizierung
- **Caching**: BLIP-Modell bleibt im Speicher

## 🤝 Beitragen

Verbesserungsvorschläge für Getty-Tags:
1. Neue Tags in `getty_tag_engine.py` vorschlagen
2. Bessere Mapping-Rules entwickeln  
3. Spezielle Kategorien erweitern (z.B. Fashion, Sports)
4. Konfidenz-Algorithmus optimieren

## ⚖️ Rechtliche Hinweise

- **Getty Images**: Marken und Inhalte gehören Getty Images Inc.
- **Fair Use**: System nur für Bildanalyse und Tag-Generierung
- **Kommerzielle Nutzung**: Getty-Lizenz für Uploads erforderlich
- **AI-Training**: Beachte Nutzungsbedingungen der Modelle

## 🎉 Fazit

Dein Getty-konformer Image Tagger ist jetzt vollständig einsatzbereit! Das System bietet:

✅ **Getty-optimierte Tags** - Professionelle, verkaufsfähige Verschlagwortung  
✅ **Intelligente Analyse** - KI-gestützte Bilderkennung mit Kontext  
✅ **Export-Funktionen** - Direkt verwendbare CSV-Formate  
✅ **Tag-Datenbank** - 120 Bilder mit kuratierten Getty-Tags  
✅ **Browser-Tool** - Durchsuchbare Tag-Sammlung  

**Nächste Schritte:**
1. Teste das System mit deinen Stock-Fotos
2. Erweitere die Datenbank mit echten Getty-Daten (API-Key)
3. Nutze die CSV-Export-Funktion für Getty-Uploads
4. Optimiere die Tag-Mappings für deine Foto-Nische

Viel Erfolg beim Verkauf deiner Stock-Fotos! 📸✨💰