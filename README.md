# 🎯 Getty Image Tagger - AI-Powered Stock Photo Tagging

Ein intelligenter Getty Images-konformer Bildanalyse-Service für Stock-Fotografen. Generiert automatisch professionelle, verkaufsfähige Tags die Getty Images Standards entsprechen.

## ✨ Features

### 🏆 Getty Images Optimierung
- **Getty-konforme Tags**: Automatische Konvertierung zu professionellen Stock-Photo-Tags
- **Konfidenz-Scores**: Farbkodierte Bewertung der Tag-Relevanz (⭐ Hoch, 🟡 Mittel, 🔵 Standard)
- **CSV-Export**: Direkt für Getty Contributor Portal verwendbar
- **Kommerzielle Fokussierung**: Bevorzugt verkaufsfähige, professionelle Begriffe

### 🤖 KI-gestützte Bildanalyse
- **BLIP-Modell**: Automatische Bildbeschreibung und Objekt-Erkennung
- **Kontextanalyse**: Erkennt Business-Settings, Indoor/Outdoor, Personen
- **Tag-Datenbank**: Über 120 kuratierte Getty-Beispiele
- **Intelligente Mappings**: Konvertiert Basis-Tags zu Getty-Standards

### 🖥️ Benutzerfreundlichkeit
- **Drag & Drop Upload**: Einfaches Hochladen von Bildern
- **Getty-Badge**: Zeigt Getty-konforme Tag-Generierung an
- **Interaktive Tags**: Klickbare Tag-Buttons mit Konfidenz-Anzeige
- **Tag-Browser**: Durchsuchbare Datenbank mit Getty-Tags
- **Copy-Funktionen**: Tags als Text oder CSV für direkten Upload

## 🚀 Installation

### ⚠️ Systemanforderungen
- **Python 3.8+** (empfohlen: Python 3.9 oder höher)
- **4GB+ RAM** (für KI-Modell)
- **2GB freier Speicherplatz** (für Modell-Download)
- **Internetverbindung** (beim ersten Start)

### 📦 Schritt-für-Schritt Installation

#### 1. **Repository klonen**
```bash
# Repository von GitHub klonen
git clone https://github.com/YOUR_USERNAME/getty-image-tagger.git
cd getty-image-tagger

# Oder: Projekt-Ordner verwenden falls bereits vorhanden
cd /Users/till/Documents/Playground/getty-image-tagger
```

#### 2. **Python Virtual Environment erstellen** (⚡ Empfohlen)
```bash
# Virtual Environment erstellen
python3 -m venv venv

# Virtual Environment aktivieren
source venv/bin/activate          # macOS/Linux
# oder für Windows:
# venv\Scripts\activate

# Überprüfen ob venv aktiv ist
which python                      # Sollte ./venv/bin/python zeigen
```

#### 3. **Python-Packages installieren**
```bash
# Pip auf neueste Version updaten
pip install --upgrade pip

# Alle Getty Image Tagger Dependencies installieren
pip install -r requirements.txt
```

**Die folgenden Packages werden automatisch installiert:**
- `Flask==3.0.3` - Web-Framework
- `torch==2.8.0` - PyTorch für KI-Modelle 
- `torchvision==0.23.0` - Computer Vision Tools
- `transformers==4.56.2` - Hugging Face Transformers (BLIP)
- `Pillow==10.4.0` - Bildverarbeitung
- `requests==2.32.3` - HTTP-Requests
- `accelerate==1.10.1` - Model Loading Optimization
- `safetensors==0.6.2` - Sichere Tensor-Serialisierung

#### 4. **Getty-Tags-Datenbank erstellen** (Optional)
```bash
# Datenbank ist bereits vorhanden, aber du kannst sie neu erstellen:
python getty_scraper.py

# Oder Datenbank durchsuchen:
python getty_browser.py --stats
```

#### 5. **Server starten** 🚀
```bash
# Getty Image Tagger starten
python app.py
```

**Erwartete Ausgabe:**
```
Lade BLIP-Modell...
✅ BLIP-Modell erfolgreich geladen!
Initialisiere Getty-Tag-Engine...
✅ Getty-Tag-Engine erfolgreich geladen!
🎯 Starte Getty Image Tagger Server...
🌍 Öffne http://127.0.0.1:5001 in deinem Browser
📸 Bereit für Getty-konforme Tag-Generierung!
```

#### 6. **Browser öffnen** 🌐
Öffne die angezeigte URL in deinem Browser (meist http://127.0.0.1:5001)

> **💡 Port-Info:** Falls Port 5000 belegt ist (macOS Control Center), verwendet das System automatisch einen anderen Port (5001, 5002, etc.)

### 🛠️ Manuelle Package-Installation (Falls requirements.txt fehlt)

```bash
# Core Dependencies
pip install Flask==3.0.3 Werkzeug==3.0.4

# AI/ML Dependencies  
pip install torch==2.8.0 torchvision==0.23.0
pip install transformers==4.56.2 accelerate==1.10.1
pip install safetensors==0.6.2

# Image Processing
pip install Pillow==10.4.0

# Utilities
pip install requests==2.32.3
```

### ✅ Installation testen

```bash
# Alle Module testen
python -c "import flask, torch, transformers, PIL; print('✅ Alle Module erfolgreich importiert!')"

# Getty-Engine testen
python -c "from getty_tag_engine import GettyTagEngine; print('✅ Getty-Engine funktioniert!')"

# Datenbank testen
python getty_browser.py --stats
```

## 🎯 Verwendung

### 📸 Getty-konformen Workflow

1. **Bild hochladen**: Drag & Drop oder klicke auf Upload-Bereich
2. **Getty-Analyse**: System analysiert automatisch mit BLIP + Getty-Engine  
3. **Tags erhalten**: 
   - ⭐ **High Confidence** (Grün): Direkte Getty-Übereinstimmung
   - 🟡 **Medium Confidence** (Orange): Konzeptuelle Ähnlichkeit  
   - 🔵 **Standard** (Blau): Allgemeine Tags
4. **Export für Getty**:
   - **Getty-Tags kopieren**: Für direktes Einfügen
   - **Als CSV kopieren**: `"corporate","business","professional"`
   - **Kontext prüfen**: Business Setting, Indoor/Outdoor, etc.

### 🔍 Getty-Tags durchsuchen

```bash
# Beliebteste Getty-Tags anzeigen
python getty_browser.py --popular --limit 20

# Nach spezifischen Tags suchen
python getty_browser.py --search "business"

# Tag-Empfehlungen für deine Keywords
python getty_browser.py --recommend "meeting" "office"

# Komplette Tag-Liste exportieren
python getty_browser.py --export my_getty_tags.txt
```

## 🖼️ Unterstützte Bildformate

- PNG
- JPG/JPEG  
- GIF
- BMP
- WEBP

## 🔧 Technische Details

- **Backend**: Flask (Python)
- **KI-Modell**: Salesforce BLIP Image Captioning
- **Frontend**: Vanilla JavaScript, CSS3
- **Bildverarbeitung**: PIL (Pillow)
- **Deep Learning**: PyTorch, Transformers

## 📁 Projektstruktur

```
image-tagger/
├── app.py                 # Flask Hauptanwendung
├── requirements.txt       # Python Abhängigkeiten
├── README.md             # Diese Datei
├── templates/            # HTML Templates
│   ├── index.html        # Upload-Seite
│   └── result.html       # Ergebnis-Seite
├── static/              # Statische Dateien
│   ├── css/
│   │   └── style.css    # Styling
│   └── js/
│       ├── upload.js    # Upload-Funktionalität
│       └── result.js    # Ergebnis-Funktionalität
└── uploads/             # Hochgeladene Bilder (wird erstellt)
```

## ⚠️ Systemanforderungen

- Python 3.8+
- Mindestens 4GB RAM (für KI-Modell)
- Internetverbindung (beim ersten Start für Modell-Download)

## 🎨 Features im Detail

### Upload-Interface
- Modernes Drag & Drop Interface
- Live-Bildvorschau
- Validierung der Dateiformate
- Loading-Animationen

### Tag-Generierung  
- Automatische Bildbeschreibung mit BLIP
- Intelligente Tag-Extraktion
- Filterung von Stop-Words
- Limitierung auf relevante Tags

### Benutzerfreundlichkeit
- Ein-Klick Kopieren einzelner Tags
- Kopieren aller Tags als kommagetrennte Liste
- Toast-Benachrichtigungen
- Keyboard-Shortcuts (Ctrl+C, Ctrl+A)
- Responsive Design

## 🐛 Fehlerbehebung

### ⚠️ Häufige Probleme

**🚀 HTTP 403 Forbidden Error:**
```bash
# Problem: macOS Control Center belegt Port 5000
# Lösung: System verwendet automatisch anderen Port (5001, 5002, etc.)
# Schaue in die Konsole-Ausgabe für den korrekten Port
```

**🤖 BLIP-Modell lädt nicht:**
```bash
# Überprüfe Internetverbindung
# Beim ersten Start: ~1GB Download
# Bei Problemen: Lösche ~/.cache/huggingface/ und versuche erneut
rm -rf ~/.cache/huggingface/transformers/
```

**💾 Getty-Engine Fehler:**
```bash
# Datenbank neu erstellen
python getty_scraper.py

# Datenbank prüfen
python getty_browser.py --stats
```

**📷 Upload funktioniert nicht:**
- **Unterstützte Formate**: PNG, JPG, JPEG, GIF, BMP, WEBP
- **Maximale Größe**: 16MB pro Datei
- **Berechtigungen**: Prüfe Ordner-Berechtigungen für `uploads/`

**🏷️ Keine Getty-Tags generiert:**
```bash
# Prüfe RAM (mindestens 4GB)
# Schaue in Konsole für Fehlermeldungen
# Teste Getty-Engine manuell:
python -c "from getty_tag_engine import GettyTagEngine; engine = GettyTagEngine(); print(engine.get_tag_suggestions('A businessman in an office'))"
```

**🔧 Python Package Konflikte:**
```bash
# Virtual Environment neu erstellen
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 🔒 Sicherheit & Rate Limiting

**✨ Integrierte Schutzmaßnahmen:**
- **Rate Limiting**: Automatischer Schutz vor zu vielen Anfragen
- **IP-Blacklisting**: Verdachtige IPs werden automatisch gesperrt
- **Request Caching**: Identische Bilder werden gecacht (1 Stunde)
- **File Validation**: Strenge Überprüfung von Dateitypen und -größen
- **Bot Detection**: Erkennung und Limitierung von Bots

**📊 Standard Rate Limits:**
```
Web Upload:    5 pro Minute
API Requests:  20 pro Minute  
Allgemein:     1000 pro Tag, 100 pro Stunde
```

**🔧 Konfiguration anpassen:**
```bash
# Produktionsumgebung (striktere Limits)
export GETTY_TAGGER_ENV=PRODUCTION

# Entwicklungsumgebung (entspannte Limits)
export GETTY_TAGGER_ENV=DEVELOPMENT

# Server starten
python app.py
```

**💬 Rate Limit Headers:**
```http
X-RateLimit-Limit: 20
X-RateLimit-Remaining: 18
X-RateLimit-Reset: 1632145200
```

### 📊 Performance Optimierung

**Für schnellere Analyse:**
- **GPU verwenden**: Installiere CUDA-Version von PyTorch
- **RAM erhöhen**: Mindestens 8GB für optimale Performance
- **SSD verwenden**: Für schnelleres Modell-Loading
- **Caching nutzen**: Identische Bilder werden automatisch gecacht

**Für Batch-Processing:**
```bash
# API für mehrere Bilder verwenden (beachte Rate Limits!)
curl -X GET "http://127.0.0.1:5001/api/tags/image1.jpg"
sleep 3  # Pause zwischen Requests
curl -X GET "http://127.0.0.1:5001/api/tags/image2.jpg"
```

**Cache-Performance:**
```bash
# Cache-Status in Logs prüfen
⚡ Cache Hit: a1b2c3d4...     # Schnelle Antwort aus Cache
💾 Cache Stored: e5f6g7h8...  # Neues Ergebnis gespeichert
```

## 📄 Lizenz

Dieses Projekt steht zur freien Verfügung. Das verwendete BLIP-Modell unterliegt der Salesforce-Lizenz.

## 🤝 Beitragen

Verbesserungsvorschläge und Pull Requests sind willkommen!

---
Erstellt mit ❤️ und KI-Power