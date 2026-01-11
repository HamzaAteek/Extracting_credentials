# استخدام قاعدة البيانات - أمثلة سريعة
## Database Usage - Quick Examples

## الحفظ التلقائي

```bash
# يتم الحفظ تلقائياً في extraction_results.db
python main.py "username: admin password: secret" --no-ml

# عرض الإحصائيات
python main.py --show-stats
```

## عرض النتائج

```bash
# عرض جميع الجلسات
python view_database.py --list

# عرض تفاصيل جلسة
python view_database.py --session 1

# البحث
python view_database.py --search "admin"
python view_database.py --type username --limit 10
```

## استخدام البرمجة

```python
from database import ExtractionDatabase

db = ExtractionDatabase()

# عرض الإحصائيات
stats = db.get_database_stats()
print(f"Total sessions: {stats['total_sessions']}")

# البحث
results = db.search_results(credential_type="username")
for r in results:
    print(r['value'])
```

