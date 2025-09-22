#!/usr/bin/env python3
"""
Security Demo für Getty Image Tagger
Zeigt Rate Limiting und Caching-Features
"""

import requests
import time
import json
from pathlib import Path

def test_rate_limiting(base_url="http://127.0.0.1:5001"):
    """Testet Rate Limiting Features"""
    print("🔒 Teste Rate Limiting Features...\n")
    
    # Test 1: Normale Requests
    print("1️⃣ Normale API-Requests:")
    for i in range(3):
        try:
            response = requests.get(f"{base_url}/")
            print(f"   Request {i+1}: Status {response.status_code}")
            
            # Rate Limit Headers anzeigen
            if 'X-RateLimit-Limit' in response.headers:
                limit = response.headers.get('X-RateLimit-Limit')
                remaining = response.headers.get('X-RateLimit-Remaining') 
                print(f"   Rate Limit: {remaining}/{limit} verbleibend")
            
            time.sleep(1)
        except requests.exceptions.RequestException as e:
            print(f"   Fehler: {e}")
    
    print()
    
    # Test 2: Schnelle Requests (Rate Limiting auslösen)
    print("2️⃣ Schnelle Requests (sollte Rate Limit auslösen):")
    for i in range(25):  # Mehr als API-Limit (20/min)
        try:
            response = requests.get(f"{base_url}/")
            if response.status_code == 429:
                print(f"   ✅ Rate Limit erreicht bei Request {i+1}")
                print(f"   📋 Response: {response.json()}")
                break
            else:
                print(f"   Request {i+1}: OK ({response.status_code})")
        except Exception as e:
            print(f"   Fehler bei Request {i+1}: {e}")
            break
    
    print()

def test_caching(base_url="http://127.0.0.1:5001"):
    """Testet Caching-Features"""
    print("💾 Teste Caching Features...\n")
    
    # Test mit einem existierenden Bild
    uploads_path = Path("uploads")
    if uploads_path.exists():
        images = list(uploads_path.glob("*.jpg")) + list(uploads_path.glob("*.png"))
        
        if images:
            image_file = images[0].name
            print(f"📸 Teste mit Bild: {image_file}")
            
            # Erste Anfrage (sollte Cache Miss sein)
            print("1️⃣ Erste API-Anfrage (Cache Miss erwartet):")
            start_time = time.time()
            try:
                response = requests.get(f"{base_url}/api/tags/{image_file}")
                end_time = time.time()
                
                if response.status_code == 200:
                    data = response.json()
                    print(f"   ✅ Erfolg in {end_time - start_time:.2f}s")
                    print(f"   📊 Tags: {len(data.get('tags', []))}")
                    print(f"   🎯 Mode: {data.get('mode', 'unknown')}")
                    cache_hit = data.get('cache_hit', False)
                    print(f"   💾 Cache Hit: {cache_hit}")
                else:
                    print(f"   ❌ Fehler: {response.status_code}")
                    return
                
            except Exception as e:
                print(f"   ❌ Request-Fehler: {e}")
                return
            
            # Kurze Pause
            time.sleep(2)
            
            # Zweite Anfrage (sollte Cache Hit sein)
            print("\n2️⃣ Zweite API-Anfrage (Cache Hit erwartet):")
            start_time = time.time()
            try:
                response = requests.get(f"{base_url}/api/tags/{image_file}")
                end_time = time.time()
                
                if response.status_code == 200:
                    data = response.json()
                    print(f"   ✅ Erfolg in {end_time - start_time:.2f}s")
                    cache_hit = data.get('cache_hit', False)
                    if cache_hit:
                        print("   ⚡ Cache Hit bestätigt! (Deutlich schneller)")
                    else:
                        print("   🤔 Kein Cache Hit (möglicherweise Cache-Miss)")
                    
                else:
                    print(f"   ❌ Fehler: {response.status_code}")
                    
            except Exception as e:
                print(f"   ❌ Request-Fehler: {e}")
        else:
            print("📭 Keine Bilder im uploads/ Ordner gefunden")
            print("💡 Lade zuerst ein Bild über die Web-UI hoch")
    else:
        print("📂 uploads/ Ordner nicht gefunden")
    
    print()

def test_security_headers(base_url="http://127.0.0.1:5001"):
    """Testet Security Headers"""
    print("🛡️ Teste Security Headers...\n")
    
    try:
        response = requests.get(base_url)
        
        security_headers = [
            'X-Content-Type-Options',
            'X-Frame-Options', 
            'X-XSS-Protection',
            'Referrer-Policy'
        ]
        
        print("🔍 Sicherheits-Headers:")
        for header in security_headers:
            value = response.headers.get(header, "❌ Nicht gesetzt")
            print(f"   {header}: {value}")
        
        print("\n📊 Rate-Limit Headers:")
        rate_headers = ['X-RateLimit-Limit', 'X-RateLimit-Remaining', 'X-RateLimit-Reset']
        for header in rate_headers:
            value = response.headers.get(header, "❌ Nicht verfügbar")
            print(f"   {header}: {value}")
            
    except Exception as e:
        print(f"❌ Fehler beim Testen der Headers: {e}")
    
    print()

def show_config_info():
    """Zeigt aktuelle Konfiguration"""
    print("⚙️ Aktuelle Sicherheitskonfiguration:\n")
    
    try:
        from rate_limit_config import CURRENT_CONFIG, ENVIRONMENT
        
        print(f"🌍 Umgebung: {ENVIRONMENT}")
        print(f"📊 Upload Limit: {CURRENT_CONFIG['upload_limit']}")  
        print(f"🔌 API Limit: {CURRENT_CONFIG['api_limit']}")
        print(f"💾 Cache TTL: {CURRENT_CONFIG['cache_ttl']} Sekunden")
        print(f"📁 Max Dateigröße: {CURRENT_CONFIG['max_file_size'] / (1024*1024):.1f}MB")
        print(f"🚫 Sperrung nach: {CURRENT_CONFIG['blocked_after_violations']} Verstößen")
        
    except ImportError:
        print("❌ Konfiguration kann nicht geladen werden")
    
    print()

def main():
    """Hauptfunktion für Security Demo"""
    print("🎯 Getty Image Tagger - Security Demo")
    print("=" * 50)
    
    # Server-Status prüfen
    base_url = "http://127.0.0.1:5001"  # Standard-Port nach Port-Konflikt-Fix
    
    try:
        response = requests.get(base_url, timeout=5)
        print(f"✅ Server läuft auf {base_url}")
        print(f"📊 Status: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print(f"❌ Server ist nicht erreichbar auf {base_url}")
        print("💡 Starte zuerst den Server mit: python app.py")
        return
    except Exception as e:
        print(f"❌ Verbindungsfehler: {e}")
        return
    
    print()
    
    # Konfiguration anzeigen
    show_config_info()
    
    # Security Tests
    test_security_headers(base_url)
    test_rate_limiting(base_url) 
    test_caching(base_url)
    
    print("🎉 Security Demo abgeschlossen!")
    print("\n💡 Tipps:")
    print("- Überwache die Logs für Cache Hits/Misses")
    print("- Teste verschiedene Umgebungen mit GETTY_TAGGER_ENV")
    print("- Prüfe Rate Limiting in der Browser-Konsole")

if __name__ == "__main__":
    main()