# دليل البدء السريع
## Quick Start Guide

## التثبيت السريع ⚡

### الخطوة 1: تثبيت المتطلبات

```bash
pip install -r requirements.txt
```

### الخطوة 2: تثبيت نماذج spaCy

```bash
python -m spacy download en_core_web_sm
```

### الخطوة 3: تحميل بيانات NLTK

```bash
python -m nltk.downloader punkt stopwords
```

### الخطوة 4: تدريب النموذج (اختياري ولكن موصى به)

```bash
# تدريب النموذج على auth.log
python train_model.py --log-file auth.log

# أو استخدام dataset موجود
python train_model.py --skip-dataset --dataset training_dataset.tsv
```

---

## الاستخدام السريع 🚀

### 1. استخدام سطر الأوامر

```bash
# تحليل نص مباشر (regex فقط)
python main.py "username: admin password: secret123" --no-ml

# تحليل ملف مع ML (يتطلب نموذج مدرب)
python main.py data.txt --ml-model trained_model.pkl

# تحليل ملف (regex فقط)
python main.py data.txt --no-ml

# حفظ النتائج في ملف JSON
python main.py data.txt -o results.json -f json --no-ml
```

### 2. استخدام البرمجة

```python
from main import CredentialExtractionSystem

# إنشاء النظام
system = CredentialExtractionSystem()

# استخراج البيانات
text = "username: admin password: secret123"
matches = system.extract(text)

# عرض النتائج
results = system.format_results(matches)
print(results)
```

### 3. تشغيل الأمثلة

```bash
python example.py
```

---

## الخيارات المتاحة

### طرق الاستخراج:
- `-m regex` : استخدام Regular Expressions فقط
- `-m ml` : استخدام Machine Learning فقط
- `-m both` : استخدام كلا الطريقتين (افتراضي)

### تنسيقات الإخراج:
- `-f text` : نص عادي (افتراضي)
- `-f json` : JSON
- `-f csv` : CSV

### أمثلة:

```bash
# استخدام regex فقط
python main.py data.txt -m regex

# حفظ كـ JSON
python main.py data.txt -o output.json -f json

# بدون Machine Learning
python main.py data.txt --no-ml
```

---

## ملاحظات مهمة ⚠️

1. تأكد من تثبيت جميع المتطلبات قبل الاستخدام
2. النموذج الافتراضي يستخدم بيانات تدريبية بسيطة
3. للحصول على نتائج أفضل، قم بتدريب النموذج على بياناتك الخاصة

---

## المساعدة

```bash
python main.py --help
```

