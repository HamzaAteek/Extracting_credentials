"""
مثال على استخدام محرك استخراج البيانات الحساسة
Example usage of the Credential Extraction Engine
"""

from main import CredentialExtractionSystem
from regex_extractor import RegexExtractor
from ml_extractor import MLExtractor


def example_1_regex_only():
    """مثال 1: استخدام Regular Expressions فقط"""
    print("\n" + "="*60)
    print("Example 1: Using Regular Expressions only")
    print("="*60)
    
    extractor = RegexExtractor()
    
    # نص يحتوي على بيانات اعتماد
    text = """
    username: admin
    password: MyP@ssw0rd123
    email: admin@example.com
    user=john_doe
    pass=secret123
    login: test@domain.com password: Test123!
    """
    
    matches = extractor.extract(text)
    
    print(f"\nFound {len(matches)} result(s):\n")
    for i, match in enumerate(matches, 1):
        print(f"{i}. Type: {match.type}")
        print(f"   Value: {match.value}")
        print(f"   Context: ...{match.context[:50]}...")
        print()


def example_2_ml_only():
    """مثال 2: استخدام Machine Learning فقط"""
    print("\n" + "="*60)
    print("Example 2: Using Machine Learning only")
    print("="*60)
    
    # محاولة تحميل نموذج مدرب
    extractor = MLExtractor(model_path="trained_model.pkl")
    
    if not extractor.is_trained:
        print("\n⚠ ML model is not trained.")
        print("Please run 'train_model.py' first to train the model.")
        print("Skipping this example...")
        return
    
    # نص للاختبار
    text = "username: admin password: secret123 email: admin@example.com"
    
    matches = extractor.extract(text)
    
    print(f"\nFound {len(matches)} result(s):\n")
    for i, match in enumerate(matches, 1):
        print(f"{i}. Type: {match.type}")
        print(f"   Value: {match.value}")
        print(f"   Context: {match.context}")
        print()


def example_3_combined():
    """مثال 3: استخدام النظام الكامل (دمج الطريقتين)"""
    print("\n" + "="*60)
    print("Example 3: Using full system (combining both methods)")
    print("="*60)
    
    system = CredentialExtractionSystem(use_ml=True)
    
    # نص يحتوي على بيانات اعتماد متنوعة
    text = """
    User credentials found:
    username: admin
    password: P@ssw0rd123
    email: admin@example.com
    
    API Configuration:
    api_key: sk_live_51H3ll0W0rld1234567890
    user=test_user
    pass=test_pass
    """
    
    matches = system.extract(text, method='both')
    results = system.format_results(matches, format='text')
    
    print(results)


def example_4_credentials_pairs():
    """مثال 4: استخراج أزواج username:password"""
    print("\n" + "="*60)
    print("Example 4: Extracting username:password pairs")
    print("="*60)
    
    extractor = RegexExtractor()
    
    text = """
    user=john_doe, password=secret123
    username: admin password: admin123
    login: test@example.com, pass: Test123!
    """
    
    pairs = extractor.extract_credentials_pairs(text)
    
    print(f"\nFound {len(pairs)} pair(s):\n")
    for i, pair in enumerate(pairs, 1):
        print(f"{i}. Username: {pair['username']}")
        print(f"   Password: {pair['password']}")
        print(f"   Context: {pair['context']}")
        print()


def example_5_file_processing():
    """مثال 5: معالجة ملف"""
    print("\n" + "="*60)
    print("Example 5: File processing")
    print("="*60)
    
    # إنشاء ملف تجريبي
    sample_file = "sample_data.txt"
    with open(sample_file, 'w', encoding='utf-8') as f:
        f.write("""
        Configuration file:
        username: admin
        password: secret123
        email: admin@example.com
        
        Database credentials:
        db_user: dbadmin
        db_pass: dbpassword123
        """)
    
    system = CredentialExtractionSystem(use_ml=False)  # استخدام regex فقط للسرعة
    
    matches = system.extract_from_file(sample_file, method='regex')
    results = system.format_results(matches, format='json')
    
    print("\nResults in JSON format:")
    print(results)
    
    # حفظ النتائج
    output_file = "results.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(results)
    
    print(f"\n✓ Results saved to {output_file}")


if __name__ == '__main__':
    print("\n" + "="*60)
    print("Examples of using the Credential Extraction Engine")
    print("="*60)
    
    # تشغيل الأمثلة
    example_1_regex_only()
    example_2_ml_only()
    example_3_combined()
    example_4_credentials_pairs()
    example_5_file_processing()
    
    print("\n" + "="*60)
    print("Examples completed")
    print("="*60)

