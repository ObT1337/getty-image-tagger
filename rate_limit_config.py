"""
Rate Limiting Konfiguration für verschiedene Anwendungsszenarien
"""

# Development (lokale Entwicklung) - Sehr entspannt
DEVELOPMENT = {
    "default_limits": ["10000 per day", "1000 per hour", "50 per minute"],
    "upload_limit": "20 per minute",
    "api_limit": "100 per minute",
    "cache_ttl": 1800,  # 30 Minuten
    "max_file_size": 16 * 1024 * 1024,  # 16MB
    "blocked_after_violations": 10
}

# Production (öffentlicher Server) - Streng aber fair
PRODUCTION = {
    "default_limits": ["1000 per day", "100 per hour", "10 per minute"],
    "upload_limit": "5 per minute", 
    "api_limit": "20 per minute",
    "cache_ttl": 3600,  # 1 Stunde
    "max_file_size": 16 * 1024 * 1024,  # 16MB
    "blocked_after_violations": 3
}

# Free Tier (kostenlose Nutzung) - Sehr limitiert
FREE_TIER = {
    "default_limits": ["100 per day", "20 per hour", "2 per minute"],
    "upload_limit": "1 per minute",
    "api_limit": "5 per minute", 
    "cache_ttl": 7200,  # 2 Stunden (längeres Caching)
    "max_file_size": 8 * 1024 * 1024,  # 8MB
    "blocked_after_violations": 2
}

# Premium (bezahlte Nutzer) - Großzügig
PREMIUM = {
    "default_limits": ["10000 per day", "1000 per hour", "50 per minute"],
    "upload_limit": "30 per minute",
    "api_limit": "200 per minute",
    "cache_ttl": 3600,  # 1 Stunde
    "max_file_size": 32 * 1024 * 1024,  # 32MB
    "blocked_after_violations": 5
}

# Enterprise (Unternehmenskunden) - Kaum Limits
ENTERPRISE = {
    "default_limits": ["100000 per day", "10000 per hour", "500 per minute"],
    "upload_limit": "100 per minute",
    "api_limit": "1000 per minute",
    "cache_ttl": 3600,  # 1 Stunde
    "max_file_size": 64 * 1024 * 1024,  # 64MB
    "blocked_after_violations": 10
}

# Aktuell aktive Konfiguration (kann über ENV-Variable gesteuert werden)
import os
ENVIRONMENT = os.environ.get('GETTY_TAGGER_ENV', 'DEVELOPMENT').upper()

CONFIGS = {
    'DEVELOPMENT': DEVELOPMENT,
    'PRODUCTION': PRODUCTION,
    'FREE_TIER': FREE_TIER,
    'PREMIUM': PREMIUM,
    'ENTERPRISE': ENTERPRISE
}

# Aktuelle Konfiguration laden
CURRENT_CONFIG = CONFIGS.get(ENVIRONMENT, DEVELOPMENT)

def get_config():
    """Gibt die aktuelle Konfiguration zurück"""
    return CURRENT_CONFIG.copy()

def get_user_tier_config(user_tier: str = 'free'):
    """Gibt Konfiguration basierend auf User-Tier zurück"""
    tier_mapping = {
        'free': FREE_TIER,
        'premium': PREMIUM, 
        'enterprise': ENTERPRISE,
        'development': DEVELOPMENT
    }
    return tier_mapping.get(user_tier.lower(), FREE_TIER)

# Spezielle Rate Limits für verschiedene Endpunkte
ENDPOINT_LIMITS = {
    'upload': {
        'free': "1 per minute",
        'premium': "10 per minute", 
        'enterprise': "50 per minute"
    },
    'api': {
        'free': "5 per minute",
        'premium': "100 per minute",
        'enterprise': "1000 per minute"
    },
    'browser': {
        'free': "10 per minute",
        'premium': "100 per minute",
        'enterprise': "unlimited"
    }
}

def get_endpoint_limit(endpoint: str, user_tier: str = 'free'):
    """Gibt Rate Limit für spezifischen Endpunkt und User-Tier zurück"""
    limits = ENDPOINT_LIMITS.get(endpoint, {})
    return limits.get(user_tier, limits.get('free', "1 per minute"))

# Suspicious Activity Thresholds
SECURITY_THRESHOLDS = {
    'rapid_requests_per_hour': {
        'free': 50,
        'premium': 500,
        'enterprise': 5000
    },
    'large_files_per_hour': {
        'free': 2,
        'premium': 20, 
        'enterprise': 100
    },
    'same_file_spam': {
        'free': 5,
        'premium': 20,
        'enterprise': 50
    }
}

def get_security_threshold(threshold_type: str, user_tier: str = 'free'):
    """Gibt Sicherheits-Schwellenwert für User-Tier zurück"""
    thresholds = SECURITY_THRESHOLDS.get(threshold_type, {})
    return thresholds.get(user_tier, thresholds.get('free', 10))

# Rate Limit Messages
RATE_LIMIT_MESSAGES = {
    'upload': {
        'de': "Zu viele Uploads. Bitte warte {retry_after} Sekunden.",
        'en': "Too many uploads. Please wait {retry_after} seconds."
    },
    'api': {
        'de': "API-Limit erreicht. Nächste Anfrage in {retry_after} Sekunden möglich.",
        'en': "API limit reached. Next request possible in {retry_after} seconds."
    },
    'general': {
        'de': "Rate-Limit erreicht. Versuche es in {retry_after} Sekunden erneut.",
        'en': "Rate limit reached. Try again in {retry_after} seconds."
    }
}

def get_rate_limit_message(endpoint: str = 'general', language: str = 'de', retry_after: int = 60):
    """Gibt passende Rate-Limit-Nachricht zurück"""
    messages = RATE_LIMIT_MESSAGES.get(endpoint, RATE_LIMIT_MESSAGES['general'])
    message = messages.get(language, messages['de'])
    return message.format(retry_after=retry_after)

# Exportiere wichtigste Funktionen
__all__ = [
    'get_config',
    'get_user_tier_config', 
    'get_endpoint_limit',
    'get_security_threshold',
    'get_rate_limit_message',
    'CURRENT_CONFIG',
    'ENVIRONMENT'
]