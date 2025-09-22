"""
Security Middleware für Getty Image Tagger
Verhindert Missbrauch und schützt vor zu vielen API-Requests
"""

from flask import request, jsonify, g
from flask_limiter import Limiter, RateLimitExceeded
from flask_limiter.util import get_remote_address
import time
import hashlib
import json
from functools import wraps
from typing import Dict, List
import os
import logging

# Setup Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SecurityManager:
    def __init__(self, app=None):
        self.app = app
        self.limiter = None
        self.blocked_ips = set()
        self.request_history = {}
        self.suspicious_patterns = {
            'rapid_requests': 100,  # Mehr als 100 Requests pro Stunde = verdächtig
            'same_file_spam': 20,   # Gleiche Datei mehr als 20x = Spam
            'large_file_abuse': 5   # Mehr als 5 große Dateien (>10MB) pro Stunde
        }
        
        if app:
            self.init_app(app)
    
    def init_app(self, app):
        """Initialisiert Security Middleware"""
        self.app = app
        
        # Flask-Limiter konfigurieren
        self.limiter = Limiter(
            app=app,
            key_func=get_remote_address,
            storage_uri="memory://",  # In-Memory Storage (für Entwicklung)
            default_limits=["1000 per day", "100 per hour", "10 per minute"]
        )
        
        # Error Handler für Rate Limiting
        @app.errorhandler(429)
        def ratelimit_handler(e):
            logger.warning(f"Rate limit exceeded: {get_remote_address()} - {e.description}")
            return jsonify({
                "error": "Rate limit exceeded",
                "message": "Zu viele Anfragen. Bitte versuche es später erneut.",
                "retry_after": e.retry_after,
                "type": "rate_limit"
            }), 429
        
        # Request Monitoring
        @app.before_request
        def monitor_request():
            self._monitor_request()
        
        # Response Headers für Sicherheit
        @app.after_request
        def add_security_headers(response):
            return self._add_security_headers(response)
    
    def _monitor_request(self):
        """Überwacht eingehende Requests auf verdächtige Muster"""
        client_ip = get_remote_address()
        current_time = time.time()
        
        # IP-Blacklist prüfen
        if client_ip in self.blocked_ips:
            logger.warning(f"Blocked IP attempted access: {client_ip}")
            return jsonify({
                "error": "Access denied",
                "message": "IP-Adresse wurde wegen Missbrauch gesperrt."
            }), 403
        
        # Request History aktualisieren
        if client_ip not in self.request_history:
            self.request_history[client_ip] = []
        
        # Alte Requests entfernen (älter als 1 Stunde)
        hour_ago = current_time - 3600
        self.request_history[client_ip] = [
            req for req in self.request_history[client_ip] 
            if req['timestamp'] > hour_ago
        ]
        
        # Aktuellen Request hinzufügen
        self.request_history[client_ip].append({
            'timestamp': current_time,
            'endpoint': request.endpoint,
            'method': request.method,
            'content_length': request.content_length or 0,
            'user_agent': request.headers.get('User-Agent', '')
        })
        
        # Verdächtige Aktivität prüfen
        self._check_suspicious_activity(client_ip)
    
    def _check_suspicious_activity(self, client_ip: str):
        """Prüft auf verdächtige Aktivitätsmuster"""
        requests = self.request_history.get(client_ip, [])
        
        if len(requests) > self.suspicious_patterns['rapid_requests']:
            logger.warning(f"Suspicious activity detected: {client_ip} - Too many requests")
            self._flag_suspicious_ip(client_ip, "excessive_requests")
        
        # Große Dateien prüfen
        large_files = sum(1 for req in requests if req['content_length'] > 10*1024*1024)
        if large_files > self.suspicious_patterns['large_file_abuse']:
            logger.warning(f"Suspicious activity detected: {client_ip} - Large file abuse")
            self._flag_suspicious_ip(client_ip, "large_file_abuse")
        
        # Bot-Detection (einfach)
        suspicious_agents = ['bot', 'crawler', 'spider', 'scraper']
        recent_requests = requests[-10:]  # Letzte 10 Requests
        if any(any(agent in req['user_agent'].lower() for agent in suspicious_agents) 
               for req in recent_requests):
            logger.info(f"Bot detected: {client_ip}")
            # Bots nicht blockieren, aber limitieren
            g.is_bot = True
    
    def _flag_suspicious_ip(self, client_ip: str, reason: str):
        """Markiert eine IP als verdächtig"""
        logger.warning(f"Flagging IP {client_ip} for {reason}")
        
        # Nach mehreren Verstößen: IP blockieren
        violations = getattr(g, 'violations', 0) + 1
        g.violations = violations
        
        if violations >= 3:
            self.blocked_ips.add(client_ip)
            logger.error(f"IP blocked: {client_ip} (violations: {violations})")
    
    def _add_security_headers(self, response):
        """Fügt Sicherheits-Headers hinzu"""
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'DENY'
        response.headers['X-XSS-Protection'] = '1; mode=block'
        response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        
        # Rate Limit Info in Headers
        if hasattr(g, 'view_rate_limit'):
            response.headers['X-RateLimit-Limit'] = str(g.view_rate_limit.limit)
            response.headers['X-RateLimit-Remaining'] = str(g.view_rate_limit.remaining)
            response.headers['X-RateLimit-Reset'] = str(g.view_rate_limit.reset_at)
        
        return response

# Decorator für spezielle Rate Limits
def rate_limit(limit_string: str):
    """Custom Rate Limiting Decorator"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Hier könnte custom Rate Limiting Logic stehen
            return f(*args, **kwargs)
        return decorated_function
    return decorator

# Middleware für File Upload Schutz
def validate_upload():
    """Validiert Upload-Requests gegen Missbrauch"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # File-spezifische Validierungen
            if 'file' in request.files:
                file = request.files['file']
                
                # Dateigrößen-Check (bereits in app.py, aber zusätzliche Sicherheit)
                if file and hasattr(file, 'content_length') and file.content_length:
                    if file.content_length > 16 * 1024 * 1024:  # 16MB
                        return jsonify({
                            "error": "File too large",
                            "message": "Datei ist zu groß (max. 16MB)"
                        }), 413
                
                # Dateitype-Validation (zusätzlich zu app.py)
                allowed_types = ['image/png', 'image/jpeg', 'image/gif', 'image/bmp', 'image/webp']
                if file.content_type not in allowed_types:
                    return jsonify({
                        "error": "Invalid file type",
                        "message": "Dateityp nicht unterstützt"
                    }), 415
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

# Cache für häufige Requests
class ResponseCache:
    def __init__(self, max_size: int = 100):
        self.cache = {}
        self.max_size = max_size
        self.access_count = {}
    
    def get_cache_key(self, image_hash: str) -> str:
        """Generiert Cache-Key für Bild-Hash"""
        return f"tags_{image_hash}"
    
    def get(self, key: str):
        """Holt Wert aus Cache"""
        if key in self.cache:
            self.access_count[key] = self.access_count.get(key, 0) + 1
            return self.cache[key]
        return None
    
    def set(self, key: str, value: dict, ttl: int = 3600):
        """Speichert Wert in Cache"""
        if len(self.cache) >= self.max_size:
            # LRU: Entferne am wenigsten genutzten Eintrag
            least_used = min(self.access_count.items(), key=lambda x: x[1])
            del self.cache[least_used[0]]
            del self.access_count[least_used[0]]
        
        self.cache[key] = {
            'data': value,
            'timestamp': time.time(),
            'ttl': ttl
        }
        self.access_count[key] = 1
    
    def is_valid(self, key: str) -> bool:
        """Prüft ob Cache-Eintrag noch gültig ist"""
        if key not in self.cache:
            return False
        
        entry = self.cache[key]
        return (time.time() - entry['timestamp']) < entry['ttl']

# Globale Cache-Instanz
response_cache = ResponseCache()

def get_image_hash(image_data: bytes) -> str:
    """Generiert Hash für Bildinhalt"""
    return hashlib.md5(image_data).hexdigest()

# Export der wichtigsten Funktionen
__all__ = [
    'SecurityManager',
    'rate_limit', 
    'validate_upload',
    'ResponseCache',
    'response_cache',
    'get_image_hash'
]