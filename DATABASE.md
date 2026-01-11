# دليل قاعدة البيانات
## Database Guide

## نظرة عامة

يتم حفظ جميع نتائج الاستخراج تلقائياً في قاعدة بيانات SQLite (`extraction_results.db`) مع كل عملية تشغيل.

---

## البنية

### الجداول

#### 1. `sessions` - الجلسات
تخزن معلومات كل عملية استخراج:
- `id` - معرف الجلسة
- `timestamp` - الطابع الزمني
- `input_type` - نوع الإدخال ('text' أو 'file')
- `input_source` - المصدر (النص أو مسار الملف)
- `method` - طريقة الاستخراج ('regex', 'ml', 'both')
- `total_matches` - عدد النتائج
- `created_at` - تاريخ الإنشاء

#### 2. `results` - النتائج
تخزن كل نتيجة مستخرجة:
- `id` - معرف النتيجة
- `session_id` - معرف الجلسة (رابط)
- `credential_type` - نوع البيانات (username, password, email, etc.)
- `value` - القيمة المستخرجة
- `context` - السياق المحيط
- `position_start` - موضع البداية
- `position_end` - موضع النهاية
- `extraction_method` - طريقة الاستخراج
- `created_at` - تاريخ الإنشاء

#### 3. `statistics` - الإحصائيات
تخزن إحصائيات كل جلسة:
- `id` - المعرف
- `session_id` - معرف الجلسة
- `username_count` - عدد أسماء المستخدمين
- `password_count` - عدد كلمات المرور
- `email_count` - عدد عناوين البريد
- `api_key_count` - عدد مفاتيح API
- `token_count` - عدد الرموز
- `credit_card_count` - عدد البطاقات الائتمانية
- `created_at` - تاريخ الإنشاء

---

## الاستخدام

### الحفظ التلقائي

بشكل افتراضي، يتم حفظ جميع النتائج تلقائياً:

```bash
# سيتم حفظ النتائج تلقائياً
python main.py "username: admin password: secret" --no-ml

# استخدام قاعدة بيانات مخصصة
python main.py data.txt --db-path custom.db

# تعطيل الحفظ في قاعدة البيانات
python main.py data.txt --no-db
```

### عرض الإحصائيات

```bash
# عرض إحصائيات قاعدة البيانات
python main.py --show-stats

# أو استخدام view_database.py
python view_database.py --stats
```

### عرض الجلسات

```bash
# عرض قائمة الجلسات
python view_database.py --list

# عرض تفاصيل جلسة محددة
python view_database.py --session 1

# عرض آخر 50 جلسة
python view_database.py --list --limit 50
```

### البحث

```bash
# البحث في النتائج
python view_database.py --search "admin"

# البحث بنوع محدد
python view_database.py --search "admin" --type username

# البحث بقيمة محددة
python view_database.py --type password --limit 10
```

### حذف الجلسات

```bash
# حذف جلسة محددة
python view_database.py --delete 1
```

---

## استخدام البرمجة

### مثال 1: الوصول إلى قاعدة البيانات

```python
from database import ExtractionDatabase

# إنشاء اتصال
db = ExtractionDatabase(db_path="extraction_results.db")

# الحصول على جميع الجلسات
sessions = db.get_all_sessions(limit=10)
for session in sessions:
    print(f"Session {session['id']}: {session['total_matches']} matches")

# الحصول على إحصائيات
stats = db.get_database_stats()
print(f"Total sessions: {stats['total_sessions']}")
print(f"Total results: {stats['total_results']}")
```

### مثال 2: البحث في النتائج

```python
from database import ExtractionDatabase

db = ExtractionDatabase()

# البحث عن جميع أسماء المستخدمين
results = db.search_results(credential_type="username", limit=100)
for result in results:
    print(f"Found: {result['value']}")

# البحث بنمط
results = db.search_results(value_pattern="admin", limit=50)
```

### مثال 3: الحصول على تفاصيل جلسة

```python
from database import ExtractionDatabase

db = ExtractionDatabase()

# الحصول على معلومات جلسة
session = db.get_session(session_id=1)
if session:
    print(f"Input: {session['input_source']}")
    print(f"Method: {session['method']}")
    print(f"Matches: {session['total_matches']}")

# الحصول على نتائج الجلسة
results = db.get_session_results(session_id=1)
for result in results:
    print(f"{result['credential_type']}: {result['value']}")

# الحصول على الإحصائيات
stats = db.get_statistics(session_id=1)
if stats:
    print(f"Usernames: {stats['username_count']}")
    print(f"Passwords: {stats['password_count']}")
```

---

## استعلامات SQL مباشرة

يمكنك أيضاً استخدام SQL مباشرة:

```python
import sqlite3

conn = sqlite3.connect("extraction_results.db")
cursor = conn.cursor()

# استعلام مخصص
cursor.execute('''
    SELECT credential_type, COUNT(*) as count
    FROM results
    GROUP BY credential_type
    ORDER BY count DESC
''')

for row in cursor.fetchall():
    print(f"{row[0]}: {row[1]}")

conn.close()
```

---

## النسخ الاحتياطي

### نسخ قاعدة البيانات

```bash
# نسخ قاعدة البيانات
cp extraction_results.db extraction_results_backup.db

# أو في Windows
copy extraction_results.db extraction_results_backup.db
```

### تصدير البيانات

```python
import sqlite3
import json

conn = sqlite3.connect("extraction_results.db")
cursor = conn.cursor()

# تصدير جميع النتائج
cursor.execute('SELECT * FROM results')
results = cursor.fetchall()

# حفظ كـ JSON
with open('export.json', 'w') as f:
    json.dump(results, f, indent=2)

conn.close()
```

---

## الصيانة

### تنظيف قاعدة البيانات

```python
from database import ExtractionDatabase

db = ExtractionDatabase()

# حذف جلسات قديمة (أقدم من 30 يوم)
# يمكنك إضافة منطق مخصص هنا

# حذف جلسة محددة
db.delete_session(session_id=1)
```

### تحسين الأداء

قاعدة البيانات تستخدم فهارس تلقائية لتحسين الأداء:
- فهرس على `sessions.timestamp`
- فهرس على `results.session_id`
- فهرس على `results.credential_type`

---

## ملاحظات

1. **الحجم**: قاعدة البيانات قد تكبر مع الوقت. راجع حجم الملف بانتظام.

2. **الأمان**: قاعدة البيانات تحتوي على بيانات حساسة. احمها بشكل مناسب.

3. **النسخ الاحتياطي**: قم بعمل نسخ احتياطية بانتظام.

4. **الأداء**: للبيانات الكبيرة جداً، قد تحتاج إلى تنظيف دوري.

---

## استكشاف الأخطاء

### خطأ: "database is locked"
**الحل:** تأكد من إغلاق جميع الاتصالات قبل فتح اتصال جديد.

### قاعدة البيانات كبيرة جداً
**الحل:** قم بحذف الجلسات القديمة أو استخدم قاعدة بيانات منفصلة.

### لا توجد نتائج محفوظة
**الحل:** تأكد من عدم استخدام `--no-db` في سطر الأوامر.

