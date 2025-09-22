import os
import uuid
import socket
from flask import Flask, render_template, request, redirect, url_for, jsonify, send_from_directory
from werkzeug.utils import secure_filename
from PIL import Image
import torch
from transformers import BlipProcessor, BlipForConditionalGeneration
import requests
from io import BytesIO
from smart_getty_similarity_tagger import SmartGettySimilarityTagger
from security_middleware import SecurityManager, validate_upload, response_cache, get_image_hash

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Security Manager initialisieren
security_manager = SecurityManager(app)

# Erlaubte Dateierweiterungen
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'}

# Globale Variablen für das Modell
processor = None
model = None
getty_tagger = None

def load_model():
    """Lädt das BLIP-Modell und Getty Similarity Tagger für Bildanalyse"""
    global processor, model, getty_tagger
    try:
        print("Lade BLIP-Modell...")
        processor = BlipProcessor.from_pretrained("Salesforce/blip-image-captioning-base")
        model = BlipForConditionalGeneration.from_pretrained("Salesforce/blip-image-captioning-base")
        print("✅ BLIP-Modell erfolgreich geladen!")
        
        print("Initialisiere Smart Getty Similarity Tagger...")
        getty_tagger = SmartGettySimilarityTagger()
        print("✅ Smart Getty Similarity Tagger erfolgreich geladen!")
        print(f"📊 Verfügbare Getty-Tags: {len(getty_tagger.available_tags)}")
        print(f"🖼️ Referenz-Bilder: {len(getty_tagger.image_profiles)}")
        
    except Exception as e:
        print(f"❌ Fehler beim Laden des Modells: {e}")
        processor = None
        model = None
        getty_tagger = None

def is_port_available(port):
    """Überprüft ob ein Port verfügbar ist"""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind(('127.0.0.1', port))
            return True
        except OSError:
            return False

def find_available_port(start_port=5000, max_tries=10):
    """Findet einen verfügbaren Port"""
    for port in range(start_port, start_port + max_tries):
        if is_port_available(port):
            return port
    return None

def allowed_file(filename):
    """Überprüft ob die Datei eine erlaubte Erweiterung hat"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def enhance_caption_with_visual_analysis(image, basic_caption):
    """Erweitert die BLIP-Caption mit visueller Analyse für bessere Getty-Tag-Zuordnung"""
    try:
        import numpy as np
        from PIL import ImageStat
        
        # Erweiterte visuelle Analyse
        enhanced_parts = [basic_caption]
        
        # 1. Farb-Analyse
        stat = ImageStat.Stat(image)
        rgb_mean = stat.mean
        
        # Dominante Farben erkennen
        if rgb_mean[0] > 180 and rgb_mean[1] > 180 and rgb_mean[2] > 180:
            enhanced_parts.append("bright lighting")
        elif rgb_mean[0] < 80 and rgb_mean[1] < 80 and rgb_mean[2] < 80:
            enhanced_parts.append("dark atmospheric mood")
        
        # Farbstiche erkennen
        r, g, b = rgb_mean
        if r > g + 30 and r > b + 30:
            enhanced_parts.append("warm red tones")
        elif b > r + 30 and b > g + 20:
            enhanced_parts.append("cool blue tones")
        elif g > r + 20 and g > b + 20:
            enhanced_parts.append("natural green colors")
        
        # 2. Kompositions-Analyse
        width, height = image.size
        aspect_ratio = width / height
        
        if aspect_ratio > 1.5:
            enhanced_parts.append("horizontal panoramic composition")
        elif aspect_ratio < 0.7:
            enhanced_parts.append("vertical portrait format")
        else:
            enhanced_parts.append("balanced square composition")
        
        # 3. Bildschärfe/Stil-Indikator
        # Konvertiere zu Graustufen für Schärfe-Analyse
        gray = image.convert('L')
        np_gray = np.array(gray)
        
        # Einfache Schärfe-Metrik durch Varianz der Gradienten
        grad_x = np.gradient(np_gray, axis=1)
        grad_y = np.gradient(np_gray, axis=0)
        sharpness = np.var(grad_x) + np.var(grad_y)
        
        if sharpness > 1000:
            enhanced_parts.append("high detail professional quality")
        elif sharpness < 200:
            enhanced_parts.append("soft artistic style")
        
        # 4. Getty-spezifische Stil-Begriffe hinzufügen
        getty_style_terms = []
        
        # Basierend auf Caption Kontext erweitern
        caption_lower = basic_caption.lower()
        
        if any(word in caption_lower for word in ['person', 'people', 'man', 'woman', 'child']):
            getty_style_terms.append("authentic lifestyle photography")
        
        if any(word in caption_lower for word in ['office', 'business', 'meeting', 'work']):
            getty_style_terms.append("corporate professional environment")
        
        if any(word in caption_lower for word in ['nature', 'landscape', 'tree', 'mountain', 'water']):
            getty_style_terms.append("scenic natural environment")
        
        if any(word in caption_lower for word in ['food', 'cooking', 'kitchen', 'restaurant']):
            getty_style_terms.append("culinary food photography")
        
        # Getty-Marketing-Begriffe
        if len(enhanced_parts) > 1:  # Nur wenn wir zusätzliche Infos haben
            getty_style_terms.append("stock photography ready")
        
        enhanced_parts.extend(getty_style_terms)
        
        # Alles zusammenfügen
        enhanced_caption = ", ".join(enhanced_parts)
        
        # Kürzen wenn zu lang
        if len(enhanced_caption) > 200:
            enhanced_caption = enhanced_caption[:197] + "..."
        
        return enhanced_caption
        
    except Exception as e:
        print(f"⚠️ Caption Enhancement Fehler: {e}")
        return basic_caption  # Fallback zum Original

def analyze_image(image_path):
    """Analysiert das Bild und generiert Getty-konforme Tags basierend auf Ähnlichkeit"""
    try:
        if processor is None or model is None or getty_tagger is None:
            return {"error": "Modell nicht geladen", "tags": ["Modell nicht geladen"]}
        
        # Bild laden
        image = Image.open(image_path).convert('RGB')
        
        # Bild für das Modell vorbereiten
        inputs = processor(image, return_tensors="pt")
        
        # Erweiterte Caption generierung
        with torch.no_grad():
            # Erste Caption - basic
            out_basic = model.generate(**inputs, max_length=50, num_beams=5)
            basic_caption = processor.decode(out_basic[0], skip_special_tokens=True)
            
            # Erweiterte Caption - detaillierter
            out_detailed = model.generate(
                **inputs, 
                max_length=80,  # Länger für mehr Details
                num_beams=8,    # Mehr Beams für bessere Qualität
                length_penalty=1.2,  # Belohnt längere Beschreibungen
                no_repeat_ngram_size=3,  # Verhindert Wiederholungen
                do_sample=True,
                top_k=50,
                top_p=0.95,
                temperature=0.7
            )
            detailed_caption = processor.decode(out_detailed[0], skip_special_tokens=True)
        
        # Wähle die bessere Caption
        caption = detailed_caption if len(detailed_caption) > len(basic_caption) else basic_caption
        
        # Erweitere Caption mit visuellen Details
        enhanced_caption = enhance_caption_with_visual_analysis(image, caption)
        
        print(f"🖼️ BLIP Basic Caption: {basic_caption}")
        print(f"🎨 BLIP Enhanced Caption: {enhanced_caption}")
        
        # Smart Getty Similarity Tagger verwenden
        try:
            # Enhanced Caption für Smart Similarity Matching verwenden
            similarity_result = getty_tagger.tag_new_image_smart(
                title=enhanced_caption,
                description="",
                max_tags=12
            )
            
            if similarity_result['suggested_tags']:
                # Tags mit Konfidenz extrahieren
                tags = [tag for tag, confidence in similarity_result['suggested_tags']]
                confidences = [confidence for tag, confidence in similarity_result['suggested_tags']]
                
                # Dictionary für Tag -> Konfidenz Mapping erstellen
                confidence_dict = dict(zip(tags, confidences))
                
                # Ähnliche Referenz-Bilder für Kontext
                reference_images = [
                    f"{img_title[:40]}... (Ähnlichkeit: {sim:.2f})"
                    for img_id, sim, img_title in similarity_result['similar_images']
                ]
                
                return {
                    "caption": enhanced_caption,
                    "tags": tags,
                    "confidence_scores": confidence_dict,
                    "reference_images": reference_images,
                    "available_tag_count": len(getty_tagger.available_tags),
                    "reference_image_count": len(getty_tagger.image_profiles),
                    "mode": "getty_similarity",
                    "message": f"Tags basierend auf {len(similarity_result['similar_images'])} ähnlichen Getty-Bildern"
                }
            else:
                return {
                    "caption": enhanced_caption,
                    "tags": ["Keine ähnlichen Bilder gefunden"],
                    "mode": "getty_similarity",
                    "message": "Keine passenden Getty-Tags gefunden"
                }
                
        except Exception as e:
            print(f"Getty Similarity Tagger Fehler: {e}")
            # Fallback zu einfacher Tag-Extraktion
            stop_words = {'a', 'an', 'the', 'is', 'are', 'with', 'of', 'in', 'on', 'at', 'to', 'for', 'and', 'or', 'but'}
            words = caption.lower().replace('.', '').replace(',', '').split()
            simple_tags = [word for word in words if word not in stop_words and len(word) > 2]
            unique_tags = list(dict.fromkeys(simple_tags))[:8]
            
            return {
                "caption": enhanced_caption,
                "tags": unique_tags if unique_tags else ["unbekannt"],
                "mode": "simple_fallback",
                "error": f"Getty-Fehler: {e}"
            }
        
    except Exception as e:
        print(f"Fehler bei der Bildanalyse: {e}")
        return {"error": f"Analyse fehlgeschlagen: {e}", "tags": ["Analyse fehlgeschlagen"]}

@app.route('/')
def index():
    """Hauptseite mit Upload-Formular"""
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
@security_manager.limiter.limit("5 per minute")  # Max 5 Uploads pro Minute
@validate_upload()
def upload_file():
    """Verarbeitet den Datei-Upload mit Rate Limiting und Caching"""
    if 'file' not in request.files:
        return redirect(request.url)
    
    file = request.files['file']
    
    if file.filename == '':
        return redirect(request.url)
    
    if file and allowed_file(file.filename):
        # Bild-Hash für Caching generieren
        file_data = file.read()
        image_hash = get_image_hash(file_data)
        
        # Cache prüfen
        cache_key = response_cache.get_cache_key(image_hash)
        if response_cache.is_valid(cache_key):
            cached_result = response_cache.get(cache_key)
            if cached_result:
                print(f"⚡ Cache Hit: {image_hash[:8]}...")
                return render_template('result.html',
                                     filename=f"cached_{image_hash[:8]}.jpg",
                                     analysis_result=cached_result['data'])
        
        # Datei zurücksetzen für Speicherung
        file.seek(0)
        
        # Sicherer Dateiname generieren
        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4()}_{filename}"
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        
        # Datei speichern
        file.save(file_path)
        
        # Bild analysieren
        analysis_result = analyze_image(file_path)
        
        # Ergebnis cachen (falls erfolgreich)
        if "error" not in analysis_result:
            response_cache.set(cache_key, analysis_result, ttl=3600)  # 1 Stunde Cache
            print(f"💾 Cache Stored: {image_hash[:8]}...")
        
        return render_template('result.html', 
                             filename=unique_filename, 
                             analysis_result=analysis_result)
    
    return redirect(url_for('index'))

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    """Stellt hochgeladene Bilder zur Verfügung"""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/api/tags/<filename>')
@security_manager.limiter.limit("20 per minute")  # API: Max 20 Requests pro Minute
def get_tags_api(filename):
    """API-Endpoint für Tag-Daten mit Rate Limiting"""
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    if os.path.exists(file_path):
        
        # Cache prüfen für bereits analysierte Dateien
        try:
            with open(file_path, 'rb') as f:
                file_data = f.read()
                image_hash = get_image_hash(file_data)
                cache_key = response_cache.get_cache_key(image_hash)
                
                if response_cache.is_valid(cache_key):
                    cached_result = response_cache.get(cache_key)
                    if cached_result:
                        cached_data = cached_result['data'].copy()
                        cached_data['cache_hit'] = True
                        print(f"⚡ API Cache Hit: {image_hash[:8]}...")
                        return jsonify(cached_data)
        except Exception as e:
            print(f"Cache check failed: {e}")
        
        # Normale Analyse wenn nicht gecached
        analysis_result = analyze_image(file_path)
        
        # Ergebnis für zukünftige API-Calls cachen
        if "error" not in analysis_result:
            try:
                with open(file_path, 'rb') as f:
                    file_data = f.read()
                    image_hash = get_image_hash(file_data)
                    cache_key = response_cache.get_cache_key(image_hash)
                    response_cache.set(cache_key, analysis_result, ttl=3600)
                    print(f"💾 API Cache Stored: {image_hash[:8]}...")
            except Exception as e:
                print(f"Cache storage failed: {e}")
        
        return jsonify(analysis_result)
    return jsonify({'error': 'Datei nicht gefunden'}), 404

if __name__ == '__main__':
    # Ordner für Uploads erstellen falls nicht vorhanden
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    # Modell laden
    load_model()
    
    # Verfügbaren Port finden
    port = find_available_port(5000)
    if port is None:
        print("❌ Kein verfügbarer Port gefunden!")
        exit(1)
    
    if port != 5000:
        print(f"⚠️  Port 5000 ist belegt (wahrscheinlich macOS Control Center)")
        print(f"🔄 Verwende Port {port} stattdessen")
    
    # Server starten
    print("🎯 Starte Getty Image Tagger Server...")
    print(f"🌍 Öffne http://127.0.0.1:{port} in deinem Browser")
    print("📸 Bereit für Getty-konforme Tag-Generierung!")
    
    try:
        app.run(debug=True, host='127.0.0.1', port=port)
    except Exception as e:
        print(f"❌ Server-Fehler: {e}")
