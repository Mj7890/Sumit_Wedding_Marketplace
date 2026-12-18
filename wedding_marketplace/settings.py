from pathlib import Path
import hashlib
import os

BASE_DIR = Path(__file__).resolve().parent.parent

# Load local .env variables if present (overrides empty env vars, preserves non-empty OS env vars)
_dotenv_path = BASE_DIR / '.env'
if _dotenv_path.is_file():
    with open(_dotenv_path, encoding='utf-8-sig') as _env_file:
        for _line in _env_file:
            _line = _line.strip()
            if _line and not _line.startswith('#') and '=' in _line:
                _k, _v = _line.split('=', 1)
                _key = _k.strip()
                _val = _v.strip().strip('"').strip("'")
                if _val and not os.environ.get(_key):
                    os.environ[_key] = _val

DEBUG = os.environ.get('DJANGO_DEBUG', 'True').strip().lower() in ('1', 'true', 'yes')

_env_secret_key = os.environ.get('DJANGO_SECRET_KEY', '').strip()
if _env_secret_key:
    SECRET_KEY = _env_secret_key
elif DEBUG:
    SECRET_KEY = hashlib.sha256(f'{BASE_DIR}:arts-by-graphic-local-dev'.encode()).hexdigest()
else:
    raise RuntimeError('DJANGO_SECRET_KEY environment variable is required when DEBUG is False.')

ALLOWED_HOSTS = [
    h.strip()
    for h in os.environ.get('DJANGO_ALLOWED_HOSTS', '127.0.0.1,localhost,192.168.1.42,192.168.1.40').split(',')
    if h.strip()
]

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    # Modular Monolith Apps
    'core',
    'accounts',
    'cards',
    'orders',
    'payments',
    'digital_videos',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',   # serves static files on PythonAnywhere
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'wedding_marketplace.middleware.SecurityHeadersMiddleware',
]

ROOT_URLCONF = 'wedding_marketplace.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'orders.context_processors.cart_count',
            ],
        },
    },
]

WSGI_APPLICATION = 'wedding_marketplace.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Asia/Kolkata'
USE_I18N = True
USE_TZ = True

STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

LOGIN_REDIRECT_URL = '/'
LOGOUT_REDIRECT_URL = '/'
LOGIN_URL = '/login/'

# ── Email Configuration ──
EMAIL_BACKEND  = 'django.core.mail.backends.console.EmailBackend'
DEFAULT_FROM_EMAIL = 'Arts By Graphic <noreply@artsbygraphic.com>'

# ── Mailbuster API (free transactional email) ──────────────────────────────
# Sign up at https://mailbuster.io and get your API key
# Set these in your environment or replace the values below:
import os
MAILBUSTER_API_KEY    = os.environ.get('MAILBUSTER_API_KEY', '')
MAILBUSTER_FROM_EMAIL = os.environ.get('MAILBUSTER_FROM_EMAIL', 'noreply@artsbygraphic.com')
MAILBUSTER_FROM_NAME  = os.environ.get('MAILBUSTER_FROM_NAME',  'Arts By Graphic')
# ─────────────────────────────────────────────────────────────────────────────
# HOW TO SET ON PYTHONANYWHERE:
# 1. Go to PythonAnywhere → Files → open this settings.py
# 2. Replace MAILBUSTER_API_KEY = os.environ.get(..., '')
#    with  MAILBUSTER_API_KEY = 'your_actual_api_key_here'
# 3. Also set MAILBUSTER_FROM_EMAIL to a verified sender in your Mailbuster account
# 4. Reload your web app

# ── PythonAnywhere / Production CSRF & Transport Security ──
if DEBUG:
    CSRF_TRUSTED_ORIGINS = [
        'https://*.pythonanywhere.com',
        'http://localhost:8000',
        'http://127.0.0.1:8000',
    ]
else:
    CSRF_TRUSTED_ORIGINS = [
        'https://*.pythonanywhere.com',
    ]
    SECURE_SSL_REDIRECT = True
    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True

# Session & browser security hardening
SESSION_COOKIE_AGE = 86400 * 7   # 7 days
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = 'Lax'
CSRF_COOKIE_SAMESITE = 'Lax'
SESSION_SAVE_EVERY_REQUEST = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = 'DENY'
SECURE_REFERRER_POLICY = 'same-origin'

# ── Google OAuth 2.0 Login (loaded strictly from environment / .env) ──
GOOGLE_OAUTH_CLIENT_ID     = os.environ.get('GOOGLE_OAUTH_CLIENT_ID', '')
GOOGLE_OAUTH_CLIENT_SECRET = os.environ.get('GOOGLE_OAUTH_CLIENT_SECRET', '')
GOOGLE_OAUTH_REDIRECT_URI  = os.environ.get('GOOGLE_OAUTH_REDIRECT_URI', '')
RAZORPAY_KEY_SECRET        = os.environ.get('RAZORPAY_KEY_SECRET', '')

# ── WhiteNoise static file serving (PythonAnywhere / production) ──
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'
