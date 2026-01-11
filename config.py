"""
إعدادات النظام
System Configuration
"""

# إعدادات محرك الاستخراج
EXTRACTION_CONFIG = {
    # حجم نافذة السياق للعرض
    'context_window': 50,
    
    # الحد الأدنى لطول كلمة المرور
    'min_password_length': 6,
    
    # الحد الأدنى لطول API key
    'min_api_key_length': 16,
    
    # استخدام NER (إذا كان متاحاً)
    'use_ner': True,
    
    # إزالة التكرارات
    'remove_duplicates': True,
}

# إعدادات Machine Learning
ML_CONFIG = {
    # عدد الأشجار في Random Forest
    'n_estimators': 300,
    
    # الحد الأقصى للعمق
    'max_depth': None,
    
    # عدد الميزات في TF-IDF
    'max_features': 8000,
    
    # نطاق n-grams
    'ngram_range': (3, 5),
    
    # استخدام char_wb analyzer
    'analyzer': 'char_wb',
}

# مسارات الملفات الافتراضية
DEFAULT_PATHS = {
    'model': 'trained_model.pkl',
    'dataset': 'training_dataset.tsv',
    'log_file': 'auth.log',
}

# التصنيفات المدعومة
SUPPORTED_CREDENTIAL_TYPES = [
    'username',
    'password',
    'email',
    'api_key',
    'token',
    'credit_card',
]

# أنماط البحث الإضافية (يمكن توسيعها)
CUSTOM_PATTERNS = {
    'ssh_key': r'ssh-rsa\s+[A-Za-z0-9+/=]+',
    'jwt_token': r'eyJ[A-Za-z0-9-_=]+\.eyJ[A-Za-z0-9-_=]+\.?[A-Za-z0-9-_.+/=]*',
    'aws_key': r'AKIA[0-9A-Z]{16}',
}

