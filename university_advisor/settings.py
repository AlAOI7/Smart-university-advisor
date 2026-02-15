# university_advisor/settings.py

import os
from pathlib import Path

# تحميل متغيرات البيئة من ملف .env (اختياري)
# Load environment variables from .env file (optional)
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    # python-dotenv غير مثبت، سنستخدم متغيرات النظام فقط
    pass

# تحديد المجلد الرئيسي للمشروع
BASE_DIR = Path(__file__).resolve().parent.parent

# مفتاح الأمان (يجب تغييره عند النشر)
SECRET_KEY = 'your-secret-key-here'

# وضع التصحيح (يجب أن يكون False عند النشر)
DEBUG = True

ALLOWED_HOSTS = []

# التطبيقات المثبتة
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.humanize',
    
    # التطبيقات المخصصة (Custom Apps)
    'accounts',  # إدارة الحسابات
    'advisor',   # نظام الإرشاد
    'majors',    # إدارة التخصصات
    'tests',     # نظام الاختبارات
    
    # حزم خارجية (External Packages)
    # 'crispy_forms',
    # 'crispy_bootstrap5',
]

# البرامج الوسيطة (Middleware)
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

# ملف إعدادات العناوين (URLs)
ROOT_URLCONF = 'university_advisor.urls'

# إعدادات القوالب (Templates)
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [os.path.join(BASE_DIR, 'templates')], # مجلد القوالب
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

# تطبيق WSGI
WSGI_APPLICATION = 'university_advisor.wsgi.application'

# قاعدة البيانات - SQLite مؤقتاً
# Database Configuration
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# التحقق من كلمات المرور
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
        'OPTIONS': {
            'min_length': 6,  # الحد الأدنى 6 أحرف
        }
    },
]

# إعدادات اللغة والتوقيت
# Language and Timezone Settings
LANGUAGE_CODE = 'en-us' # تم التغيير إلى الإنجليزية
TIME_ZONE = 'Asia/Riyadh' # التوقيت: الرياض
USE_I18N = True # تفعيل التدويل
USE_L10N = True # تفعيل التوطين
USE_TZ = True # استخدام التوقيت المنطقة

# الملفات الثابتة (Static Files)
STATIC_URL = 'static/'
STATICFILES_DIRS = [os.path.join(BASE_DIR, 'static')]
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')

# ملفات الوسائط (Media Files)
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

# إعدادات تسجيل الدخول والخروج
LOGIN_REDIRECT_URL = 'home' # التوجيه بعد تسجيل الدخول
LOGOUT_REDIRECT_URL = 'home' # التوجيه بعد تسجيل الخروج
LOGIN_URL = 'login' # رابط صفحة تسجيل الدخول

# الحقل التلقائي للمفاتيح الأساسية
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# إعدادات Google Gemini API
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', 'your_api_key_here')

# إعدادات التسجيل (Logging)
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'INFO',
    },
    'loggers': {
        'advisor': {
            'handlers': ['console'],
            'level': 'DEBUG',
            'propagate': False,
        },
    },
}