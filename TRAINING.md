# دليل تدريب النموذج
## Model Training Guide

## نظرة عامة

يحتاج نموذج Machine Learning إلى التدريب قبل الاستخدام. يمكنك تدريبه على ملف `auth.log` أو أي بيانات أخرى.

---

## الطريقة السريعة

### تدريب على auth.log

```bash
python train_model.py --log-file auth.log
```

سيقوم السكريبت بـ:
1. قراءة ملف `auth.log`
2. استخراج أسماء المستخدمين والبيانات الحساسة
3. إنشاء ملف dataset (`training_dataset.tsv`)
4. تدريب النموذج
5. حفظ النموذج المدرب (`trained_model.pkl`)

---

## الخيارات المتاحة

### استخدام ملف log مختلف

```bash
python train_model.py --log-file /path/to/your/logfile.log
```

### استخدام dataset موجود

إذا كان لديك ملف dataset جاهز بصيغة TSV:

```bash
python train_model.py --skip-dataset --dataset your_dataset.tsv
```

### حفظ النموذج في مسار مختلف

```bash
python train_model.py --log-file auth.log --model my_model.pkl
```

---

## صيغة ملف Dataset

ملف TSV يجب أن يكون بالصيغة التالية:

```
label<TAB>text
```

مثال:

```
username	user: admin login: admin
password	password: secret123
email	email: admin@example.com
normal	This is normal text without credentials
```

### التصنيفات المدعومة:

- `username` - أسماء المستخدمين
- `password` - كلمات المرور
- `email` - عناوين البريد الإلكتروني
- `api_key` - مفاتيح API
- `token` - الرموز المميزة
- `normal` - نص عادي (لا يحتوي على بيانات حساسة)

---

## استخدام النموذج المدرب

بعد التدريب، استخدم النموذج مع `main.py`:

```bash
python main.py <input> --ml-model trained_model.pkl
```

---

## أمثلة متقدمة

### تدريب مخصص

يمكنك تعديل `train_model.py` لإضافة بيانات تدريبية خاصة بك:

```python
# في train_model.py
additional_positive = [
    ("username: admin password: secret123", "username"),
    ("email: user@domain.com", "email"),
    # أضف المزيد...
]
```

### استخدام dataset كبير

للملفات الكبيرة، يمكنك تقسيمها:

```bash
# تقسيم الملف
head -n 10000 auth.log > auth_small.log

# تدريب على جزء صغير أولاً
python train_model.py --log-file auth_small.log
```

---

## استكشاف الأخطاء

### خطأ: "Dataset is empty or invalid"

- تأكد من أن ملف dataset يحتوي على بيانات بصيغة صحيحة
- تحقق من وجود علامات التبويب (TAB) بين التصنيف والنص

### خطأ: "Model not trained"

- تأكد من تشغيل `train_model.py` أولاً
- تحقق من وجود ملف `trained_model.pkl`

### أداء ضعيف

- أضف المزيد من بيانات التدريب
- تأكد من وجود توازن بين الأمثلة الإيجابية والسلبية
- جرب تعديل معاملات النموذج في `ml_extractor.py`

---

## ملاحظات

- النموذج الافتراضي يستخدم Random Forest مع 300 شجرة
- يمكنك تعديل المعاملات في `ml_extractor.py` لتحسين الأداء
- التدريب قد يستغرق بضع دقائق حسب حجم البيانات

