# محرك استخراج متقدم للبيانات الحساسة
## Advanced Credential Extraction Engine

نظام متقدم ومحترف لاستخراج أسماء المستخدمين وكلمات المرور والبيانات الحساسة الأخرى من النصوص المعترضة باستخدام Regular Expressions المعقدة وخوارزميات Machine Learning المتقدمة.

---

## 📋 جدول المحتويات

- [المميزات](#المميزات-)
- [التثبيت](#التثبيت-)
- [البدء السريع](#البدء-السريع-)
- [التدريب](#التدريب-)
- [الاستخدام](#الاستخدام-)
- [البنية البرمجية](#البنية-البرمجية-)
- [الأمثلة](#الأمثلة-)
- [التوثيق](#التوثيق-)
- [الاختبارات](#الاختبارات-)
- [الملاحظات المهمة](#الملاحظات-المهمة-)

---

## المميزات ✨

### 🔍 محرك استخراج متعدد الطبقات

#### 1. Regular Expressions (Regex)
- ✅ أنماط متقدمة ومعقدة للبحث عن:
  - أسماء المستخدمين (usernames)
  - كلمات المرور (passwords)
  - عناوين البريد الإلكتروني (emails)
  - مفاتيح API (API keys)
  - الرموز المميزة (tokens)
  - أرقام البطاقات الائتمانية (credit cards)
- ✅ استخراج أزواج username:password
- ✅ إزالة التكرارات التلقائية
- ✅ استخراج السياق المحيط

#### 2. Machine Learning (ML)
- ✅ Named Entity Recognition (NER) باستخدام spaCy
- ✅ تصنيف النصوص باستخدام Random Forest (300 شجرة)
- ✅ Character-level TF-IDF vectorization
- ✅ استخراج الميزات التلقائية
- ✅ حفظ وتحميل النماذج المدربة

#### 3. دمج الطريقتين
- ✅ استخدام كلا النهجين معاً للحصول على أفضل النتائج
- ✅ دقة عالية مع Regex وسياق أفضل مع ML
- ✅ قابلية التخصيص الكاملة

---

## التثبيت 📦

### المتطلبات الأساسية

- Python 3.8 أو أحدث
- pip (مدير حزم Python)

### خطوات التثبيت

#### 1. استنساخ أو تحميل المشروع

```bash
# إذا كان المشروع في Git
git clone <repository-url>
cd "Task 3"

# أو ببساطة قم بتحميل الملفات
```

#### 2. تثبيت المتطلبات

```bash
pip install -r requirements.txt
```

#### 3. تثبيت نماذج spaCy

```bash
# تثبيت نموذج spaCy للغة الإنجليزية
python -m spacy download en_core_web_sm
```

**ملاحظة:** إذا واجهت مشاكل في التثبيت، تأكد من:
- وجود اتصال بالإنترنت
- صلاحيات التثبيت في النظام
- تحديث pip: `pip install --upgrade pip`

#### 4. (اختياري) تحميل بيانات NLTK

```bash
python -m nltk.downloader punkt stopwords
```

---

## البدء السريع 🚀

### الطريقة الأولى: استخدام Regex فقط (الأسرع)

```bash
# تحليل نص مباشر
python main.py "username: admin password: secret123" --no-ml

# تحليل ملف
python main.py data.txt --no-ml

# حفظ النتائج
python main.py data.txt -o results.json -f json --no-ml
```

### الطريقة الثانية: استخدام ML (يتطلب تدريب)

#### الخطوة 1: تدريب النموذج

```bash
# تدريب على ملف auth.log
python train_model.py --log-file auth.log

# سيتم إنشاء:
# - training_dataset.tsv (البيانات التدريبية)
# - trained_model.pkl (النموذج المدرب)
```

#### الخطوة 2: استخدام النموذج المدرب

```bash
# تحليل مع ML
python main.py data.txt --ml-model trained_model.pkl

# أو دمج الطريقتين
python main.py data.txt --ml-model trained_model.pkl -m both
```

---

## التدريب 🎓

### نظرة عامة

النموذج يحتاج إلى التدريب قبل الاستخدام. يمكنك تدريبه على:
- ملفات سجلات النظام (auth.log)
- بيانات مخصصة بصيغة TSV
- بياناتك الخاصة

### الطريقة 1: التدريب على auth.log

```bash
python train_model.py --log-file auth.log
```

**ما يحدث:**
1. قراءة ملف auth.log
2. استخراج أسماء المستخدمين والبيانات الحساسة
3. إنشاء ملف dataset (`training_dataset.tsv`)
4. تدريب النموذج
5. حفظ النموذج (`trained_model.pkl`)

### الطريقة 2: استخدام dataset موجود

إذا كان لديك ملف dataset جاهز:

```bash
python train_model.py --skip-dataset --dataset your_dataset.tsv
```

### صيغة ملف Dataset

ملف TSV يجب أن يكون بالصيغة التالية:

```
label<TAB>text
```

**مثال:**

```
username	user: admin login: admin
password	password: secret123
email	email: admin@example.com
normal	This is normal text without credentials
```

**التصنيفات المدعومة:**
- `username` - أسماء المستخدمين
- `password` - كلمات المرور
- `email` - عناوين البريد الإلكتروني
- `api_key` - مفاتيح API
- `token` - الرموز المميزة
- `normal` - نص عادي (لا يحتوي على بيانات حساسة)

### خيارات التدريب

```bash
# استخدام ملف log مختلف
python train_model.py --log-file /path/to/logfile.log

# حفظ النموذج في مسار مختلف
python train_model.py --log-file auth.log --model my_model.pkl

# استخدام dataset موجود
python train_model.py --skip-dataset --dataset training_dataset.tsv --model custom_model.pkl
```

**للمزيد من التفاصيل:** راجع [TRAINING.md](TRAINING.md)

---

## الاستخدام 🚀

### استخدام سطر الأوامر

#### الخيارات الأساسية

```bash
python main.py <input> [options]
```

**المعاملات:**
- `<input>` - النص أو مسار الملف المراد تحليله

**الخيارات:**
- `-m, --method` - طريقة الاستخراج: `regex`, `ml`, `both` (افتراضي: `both`)
- `-o, --output` - مسار ملف الإخراج (اختياري)
- `-f, --format` - تنسيق الإخراج: `text`, `json`, `csv` (افتراضي: `text`)
- `--no-ml` - عدم استخدام Machine Learning
- `--ml-model` - مسار النموذج المدرب (مطلوب عند استخدام ML)

#### أمثلة عملية

##### 1. تحليل نص مباشر

```bash
# استخدام regex فقط
python main.py "username: admin password: secret123" --no-ml

# استخدام ML (يتطلب نموذج مدرب)
python main.py "username: admin password: secret123" --ml-model trained_model.pkl
```

##### 2. تحليل ملف

```bash
# تحليل ملف نصي
python main.py data.txt --no-ml

# تحليل ملف مع ML
python main.py data.txt --ml-model trained_model.pkl

# تحليل ملف مع كلا الطريقتين
python main.py data.txt --ml-model trained_model.pkl -m both
```

##### 3. حفظ النتائج

```bash
# حفظ كـ JSON
python main.py data.txt -o results.json -f json --no-ml

# حفظ كـ CSV
python main.py data.txt -o results.csv -f csv --no-ml

# حفظ كـ نص
python main.py data.txt -o results.txt -f text --no-ml
```

##### 4. أمثلة متقدمة

```bash
# تحليل ملف كبير مع ML
python main.py large_file.log --ml-model trained_model.pkl -o output.json -f json

# استخدام regex فقط للسرعة
python main.py data.txt -m regex -o quick_results.txt

# دمج الطريقتين مع حفظ مفصل
python main.py data.txt --ml-model trained_model.pkl -m both -o detailed_results.json -f json
```

### استخدام البرمجة (Python API)

#### مثال 1: استخدام Regex فقط

```python
from main import CredentialExtractionSystem

# إنشاء النظام بدون ML
system = CredentialExtractionSystem(use_ml=False)

# استخراج البيانات
text = "username: admin password: secret123 email: admin@example.com"
matches = system.extract(text, method='regex')

# عرض النتائج
results = system.format_results(matches, format='text')
print(results)
```

#### مثال 2: استخدام ML

```python
from main import CredentialExtractionSystem

# إنشاء النظام مع ML
system = CredentialExtractionSystem(
    use_ml=True,
    ml_model_path='trained_model.pkl'
)

# استخراج البيانات
text = "username: admin password: secret123"
matches = system.extract(text, method='both')

# عرض النتائج كـ JSON
results = system.format_results(matches, format='json')
print(results)
```

#### مثال 3: معالجة ملف

```python
from main import CredentialExtractionSystem

system = CredentialExtractionSystem(use_ml=False)

# استخراج من ملف
matches = system.extract_from_file('data.txt', method='regex')

# حفظ النتائج
results = system.format_results(matches, format='json')
with open('output.json', 'w', encoding='utf-8') as f:
    f.write(results)
```

#### مثال 4: استخدام RegexExtractor مباشرة

```python
from regex_extractor import RegexExtractor

extractor = RegexExtractor()

# استخراج البيانات
text = "user=admin password=secret123"
matches = extractor.extract(text)

# عرض النتائج
for match in matches:
    print(f"Type: {match.type}")
    print(f"Value: {match.value}")
    print(f"Context: {match.context}")
    print(f"Position: {match.position}")
    print()

# استخراج أزواج username:password
pairs = extractor.extract_credentials_pairs(text)
for pair in pairs:
    print(f"Username: {pair['username']}")
    print(f"Password: {pair['password']}")
```

#### مثال 5: استخدام MLExtractor مباشرة

```python
from ml_extractor import MLExtractor

# تحميل نموذج مدرب
extractor = MLExtractor(model_path='trained_model.pkl')

# استخراج البيانات
text = "username: admin password: secret123"
matches = extractor.extract(text)

# عرض النتائج
for match in matches:
    print(f"{match.type}: {match.value}")
```

---

## البنية البرمجية 🏗️

```
.
├── regex_extractor.py      # محرك استخراج باستخدام Regular Expressions
├── ml_extractor.py         # محرك استخراج باستخدام Machine Learning
├── main.py                 # النظام الرئيسي وواجهة سطر الأوامر
├── train_model.py          # سكريبت تدريب النموذج
├── config.py               # إعدادات النظام
├── test_basic.py           # اختبارات أساسية
├── example.py              # أمثلة استخدام
├── requirements.txt        # المتطلبات
├── README.md              # هذا الملف (الدليل الرئيسي)
├── QUICKSTART.md          # دليل البدء السريع
├── TRAINING.md            # دليل التدريب المفصل
├── CHANGELOG.md           # سجل التغييرات
└── .gitignore             # ملفات Git للتجاهل
```

### الملفات الرئيسية:

#### 1. `regex_extractor.py`
محرك استخراج باستخدام Regular Expressions المتقدمة.

**الفئات:**
- `CredentialMatch` - فئة لتخزين البيانات المستخرجة
- `RegexExtractor` - المحرك الرئيسي

**الوظائف الرئيسية:**
- `extract()` - استخراج جميع البيانات الحساسة
- `extract_credentials_pairs()` - استخراج أزواج username:password
- `extract_from_file()` - استخراج من ملف

#### 2. `ml_extractor.py`
محرك استخراج باستخدام Machine Learning.

**الفئات:**
- `MLExtractor` - المحرك الرئيسي

**الوظائف الرئيسية:**
- `train()` - تدريب النموذج
- `predict_label()` - التنبؤ بتصنيف النص
- `extract()` - استخراج البيانات الحساسة
- `load_dataset()` - تحميل بيانات التدريب
- `save_model()` / `load_model()` - حفظ وتحميل النموذج

#### 3. `main.py`
النظام الرئيسي الذي يجمع بين المحركين.

**الفئات:**
- `CredentialExtractionSystem` - النظام الشامل

**الوظائف الرئيسية:**
- `extract()` - استخراج باستخدام الطريقة المحددة
- `extract_from_file()` - استخراج من ملف
- `format_results()` - تنسيق النتائج (text, JSON, CSV)

#### 4. `train_model.py`
سكريبت لتدريب النموذج على بيانات حقيقية.

**الوظائف الرئيسية:**
- `extract_credentials_from_auth_log()` - استخراج البيانات من auth.log
- `create_dataset_file()` - إنشاء ملف dataset
- `main()` - الدالة الرئيسية

---

## الأمثلة 📝

### مثال 1: استخراج بسيط

```python
from regex_extractor import RegexExtractor

extractor = RegexExtractor()
text = "username: admin password: MyP@ssw0rd123"
matches = extractor.extract(text)

for match in matches:
    print(f"{match.type}: {match.value}")
```

**النتيجة:**
```
username: admin
password: MyP@ssw0rd123
```

### مثال 2: استخراج أزواج

```python
from regex_extractor import RegexExtractor

extractor = RegexExtractor()
text = "user=john_doe, password=secret123"
pairs = extractor.extract_credentials_pairs(text)

for pair in pairs:
    print(f"Username: {pair['username']}")
    print(f"Password: {pair['password']}")
```

### مثال 3: استخدام النظام الكامل

```python
from main import CredentialExtractionSystem

system = CredentialExtractionSystem(use_ml=False)

text = """
User credentials found:
username: admin
password: P@ssw0rd123
email: admin@example.com

API Configuration:
api_key: sk_live_51H3ll0W0rld1234567890
"""

matches = system.extract(text, method='regex')
results = system.format_results(matches, format='json')
print(results)
```

### مثال 4: تدريب مخصص

```python
from ml_extractor import MLExtractor

extractor = MLExtractor()

# بيانات التدريب
X = [
    "username: admin password: secret",
    "user=test pass=test123",
    "email: user@domain.com password: pass123",
    "This is normal text",
    "Regular content here",
]

y = ['username', 'username', 'email', 'normal', 'normal']

# التدريب
extractor.train(X, y)

# حفظ النموذج
extractor.save_model('custom_model.pkl')

# الاستخدام
matches = extractor.extract("username: admin password: secret")
for match in matches:
    print(f"{match.type}: {match.value}")
```

### مثال 5: معالجة ملف كبير

```python
from main import CredentialExtractionSystem

system = CredentialExtractionSystem(use_ml=False)

# استخراج من ملف
matches = system.extract_from_file('large_log_file.txt', method='regex')

# حفظ النتائج
results = system.format_results(matches, format='json')
with open('extracted_credentials.json', 'w', encoding='utf-8') as f:
    f.write(results)

print(f"Extracted {len(matches)} credentials")
```

---

## التوثيق 📚

### الملفات التوثيقية

- **[README.md](README.md)** - هذا الملف (الدليل الرئيسي الشامل)
- **[QUICKSTART.md](QUICKSTART.md)** - دليل البدء السريع
- **[TRAINING.md](TRAINING.md)** - دليل التدريب المفصل
- **[CHANGELOG.md](CHANGELOG.md)** - سجل التغييرات

### الحصول على المساعدة

```bash
# مساعدة main.py
python main.py --help

# مساعدة train_model.py
python train_model.py --help
```

---

## الاختبارات 🧪

### تشغيل الاختبارات الأساسية

```bash
python test_basic.py
```

**ما يتم اختباره:**
- ✅ استخراج أسماء المستخدمين
- ✅ استخراج كلمات المرور
- ✅ استخراج البريد الإلكتروني
- ✅ استخراج أزواج username:password
- ✅ تهيئة وتدريب النموذج
- ✅ التنبؤ بالتصنيفات
- ✅ تنسيق النتائج

### إضافة اختبارات مخصصة

يمكنك إضافة اختباراتك الخاصة في `test_basic.py`:

```python
def test_custom_pattern(self):
    """اختبار نمط مخصص"""
    extractor = RegexExtractor()
    text = "custom_pattern: value123"
    matches = extractor.extract(text)
    # اختباراتك هنا
```

---

## الأنماط المدعومة 🔍

### Regular Expressions Patterns

#### أسماء المستخدمين:
```regex
user(?:name)?\s*[:=]\s*["\']?([\w\-\.@]+)["\']?
username\s*[:=]\s*["\']?([\w\-\.@]+)["\']?
login\s*[:=]\s*["\']?([\w\-\.@]+)["\']?
```

#### كلمات المرور:
```regex
pass(?:word)?\s*[:=]\s*["\']?([^\s"\']+)["\']?
pwd\s*[:=]\s*["\']?([^\s"\']+)["\']?
secret\s*[:=]\s*["\']?([^\s"\']+)["\']?
```

#### البريد الإلكتروني:
```regex
([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})
```

#### API Keys:
```regex
api[_-]?key\s*[:=]\s*["\']?([a-zA-Z0-9_\-]{20,})["\']?
```

#### Tokens:
```regex
token\s*[:=]\s*["\']?([A-Za-z0-9\.\-_]{16,})["\']?
access[_-]?token\s*[:=]\s*["\']?([A-Za-z0-9\.\-_]{16,})["\']?
```

---

## الملاحظات المهمة ⚠️

### الأمان والخصوصية

1. **الاستخدام القانوني فقط**: هذا النظام مخصص للاستخدام في بيئات آمنة ومرخصة فقط (مثل اختبار الاختراق المصرح به، تحليل السجلات الخاصة بك).

2. **الخصوصية**: تأكد من الحصول على الإذن قبل تحليل أي بيانات.

3. **حماية البيانات**: لا تشارك البيانات الحساسة المستخرجة مع أطراف غير مصرح لها.

### الأداء والتحسين

1. **السرعة**: استخدام Regex فقط أسرع من ML. استخدم `--no-ml` للسرعة.

2. **الدقة**: استخدام ML مع Regex يعطي أفضل دقة. استخدم `-m both` مع نموذج مدرب.

3. **الذاكرة**: الملفات الكبيرة قد تحتاج إلى معالجة على دفعات.

4. **التدريب**: النموذج المدرب على بياناتك الخاصة يعطي نتائج أفضل.

### استكشاف الأخطاء

#### خطأ: "ML model is not trained"
**الحل:** قم بتدريب النموذج أولاً:
```bash
python train_model.py --log-file auth.log
```

#### خطأ: "Dataset is empty or invalid"
**الحل:** تأكد من صيغة ملف dataset (TSV مع TAB بين التصنيف والنص)

#### خطأ: "spaCy model not found"
**الحل:** قم بتثبيت النموذج:
```bash
python -m spacy download en_core_web_sm
```

#### أداء ضعيف
**الحلول:**
- أضف المزيد من بيانات التدريب
- تأكد من توازن الأمثلة الإيجابية والسلبية
- جرب تعديل المعاملات في `ml_extractor.py`

---

## التطوير المستقبلي 🔮

- [ ] دعم لغات متعددة (العربية، الفرنسية، إلخ)
- [ ] نماذج Deep Learning (TensorFlow/PyTorch)
- [ ] واجهة مستخدم رسومية (GUI)
- [ ] تحليل الملفات الثنائية
- [ ] دعم قواعد البيانات
- [ ] تصدير إلى قواعد بيانات
- [ ] API RESTful
- [ ] دعم Docker
- [ ] تحليل في الوقت الفعلي (Real-time)

---

## المساهمة 🤝

نرحب بالمساهمات! يرجى:

1. Fork المشروع
2. إنشاء branch للميزة الجديدة (`git checkout -b feature/AmazingFeature`)
3. Commit التغييرات (`git commit -m 'Add some AmazingFeature'`)
4. Push إلى Branch (`git push origin feature/AmazingFeature`)
5. فتح Pull Request

---

## الترخيص 📄

هذا المشروع مخصص للأغراض التعليمية والبحثية فقط.

**تحذير:** استخدام هذا النظام لاستخراج بيانات اعتماد بدون إذن صريح يعتبر غير قانوني. استخدمه فقط في بيئات آمنة ومرخصة.

---

## الدعم 💬

لأي استفسارات أو مشاكل:

1. راجع [QUICKSTART.md](QUICKSTART.md) للبدء السريع
2. راجع [TRAINING.md](TRAINING.md) لدليل التدريب
3. راجع قسم "استكشاف الأخطاء" أعلاه
4. افتح Issue في المستودع

---

## الشكر والتقدير 🙏

- spaCy للمكتبة الرائعة
- scikit-learn للتعلم الآلي
- المجتمع المفتوح المصدر

---

**تم التطوير بواسطة:** Professional Security Engineer Style  
**الإصدار:** 1.0.0  
**آخر تحديث:** 2024
