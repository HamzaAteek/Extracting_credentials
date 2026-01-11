"""
سكريبت لتدريب النموذج على بيانات auth.log
Script to train the ML model on auth.log data
"""

import re
import os
from typing import List, Tuple
from collections import Counter
from ml_extractor import MLExtractor, SUPPORTED_LABELS
from regex_extractor import RegexExtractor


def extract_credentials_from_auth_log(log_file: str) -> Tuple[List[str], List[str]]:
    """
    استخراج بيانات الاعتماد من ملف auth.log
    
    Args:
        log_file: مسار ملف auth.log
        
    Returns:
        (X, y) حيث X هي النصوص و y هي التصنيفات
    """
    X = []
    y = []
    
    # استخدام regex extractor لاستخراج البيانات
    regex_extractor = RegexExtractor()
    
    print(f"Reading {log_file}...")
    with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
        lines = f.readlines()
    
    print(f"Processing {len(lines)} lines...")
    
    # أنماط للبحث في سجلات auth.log
    username_patterns = [
        r'Accepted publickey for (\w+)',
        r'Invalid user (\w+)',
        r'session opened for user (\w+)',
        r'for user (\w+)',
    ]
    
    # أمثلة إيجابية من السجلات
    positive_count = 0
    negative_count = 0
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        # البحث عن أسماء المستخدمين في السجلات
        found_username = False
        for pattern in username_patterns:
            match = re.search(pattern, line, re.IGNORECASE)
            if match:
                username = match.group(1)
                # إنشاء نص يحتوي على بيانات اعتماد
                credential_text = f"user: {username} login: {username}"
                X.append(credential_text)
                y.append("username")
                positive_count += 1
                found_username = True
                break
        
        # البحث عن أنماط أخرى
        if 'password' in line.lower() or 'passwd' in line.lower():
            # استخراج أي بيانات اعتماد من السطر
            matches = regex_extractor.extract(line)
            if matches:
                for match in matches:
                    X.append(line)
                    y.append(match.type)
                    positive_count += 1
                    found_username = True
                    break
        
        # أمثلة سلبية (سجلات عادية بدون بيانات اعتماد)
        if not found_username and negative_count < positive_count * 2:
            # استخدام سجلات عادية كأمثلة سلبية
            if any(keyword in line.lower() for keyword in ['listening', 'watching', 'systemd', 'cron']):
                X.append(line)
                y.append("normal")
                negative_count += 1
    
    # إضافة أمثلة إضافية للتدريب
    print("Adding additional training examples...")
    
    # أمثلة إيجابية إضافية
    additional_positive = [
        ("username: admin password: secret123", "username"),
        ("user=john_doe pass=MyP@ssw0rd", "username"),
        ("login: test@example.com password: Test123!", "email"),
        ("username: 'admin' password: 'admin123'", "username"),
        ("user: admin, password: password", "username"),
        ("email: user@domain.com password: pass123", "email"),
        ("username=test password=test123", "username"),
        ("login: admin pass: secret", "username"),
        ("api_key: sk_live_51H3ll0W0rld1234567890", "api_key"),
        ("token: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9", "token"),
        ("access_token: abc123def456ghi789", "token"),
    ]
    
    for text, label in additional_positive:
        X.append(text)
        y.append(label)
        positive_count += 1
    
    # أمثلة سلبية إضافية
    additional_negative = [
        ("This is a normal text without credentials", "normal"),
        ("The weather is nice today", "normal"),
        ("I went to the store and bought some groceries", "normal"),
        ("Hello world, this is a test", "normal"),
        ("Random text without any sensitive information", "normal"),
        ("Lorem ipsum dolor sit amet", "normal"),
        ("Just some regular content here", "normal"),
        ("No credentials in this text at all", "normal"),
        ("Server listening on 0.0.0.0 port 22", "normal"),
        ("System started successfully", "normal"),
    ]
    
    for text, label in additional_negative:
        X.append(text)
        y.append(label)
        negative_count += 1
    
    print(f"\nDataset statistics:")
    print(f"  Positive examples: {positive_count}")
    print(f"  Negative examples: {negative_count}")
    print(f"  Total examples: {len(X)}")
    
    # إحصائيات حسب النوع
    label_counts = Counter(y)
    print(f"\nLabel distribution:")
    for label, count in label_counts.items():
        print(f"  {label}: {count}")
    
    return X, y


def create_dataset_file(log_file: str, output_file: str):
    """
    إنشاء ملف dataset بصيغة TSV من auth.log
    
    Args:
        log_file: مسار ملف auth.log
        output_file: مسار ملف الإخراج (TSV)
    """
    X, y = extract_credentials_from_auth_log(log_file)
    
    print(f"\nWriting dataset to {output_file}...")
    with open(output_file, 'w', encoding='utf-8') as f:
        for text, label in zip(X, y):
            # تنظيف النص من علامات التبويب
            text_clean = text.replace('\t', ' ').replace('\n', ' ')
            f.write(f"{label}\t{text_clean}\n")
    
    print(f"✓ Dataset saved to {output_file}")
    return output_file


def main():
    """الدالة الرئيسية"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Train ML model on auth.log data',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        '--log-file',
        default='auth.log',
        help='Path to auth.log file (default: auth.log)'
    )
    
    parser.add_argument(
        '--dataset',
        default='training_dataset.tsv',
        help='Path to output dataset file (default: training_dataset.tsv)'
    )
    
    parser.add_argument(
        '--model',
        default='trained_model.pkl',
        help='Path to save trained model (default: trained_model.pkl)'
    )
    
    parser.add_argument(
        '--skip-dataset',
        action='store_true',
        help='Skip dataset creation and use existing dataset file'
    )
    
    args = parser.parse_args()
    
    # إنشاء dataset من auth.log
    if not args.skip_dataset:
        if not os.path.exists(args.log_file):
            print(f"Error: {args.log_file} not found!")
            return
        
        dataset_file = create_dataset_file(args.log_file, args.dataset)
    else:
        dataset_file = args.dataset
        if not os.path.exists(dataset_file):
            print(f"Error: {dataset_file} not found!")
            return
    
    # تحميل dataset وتدريب النموذج
    print(f"\n{'='*60}")
    print("Training ML model...")
    print(f"{'='*60}\n")
    
    extractor = MLExtractor()
    
    try:
        X, y = extractor.load_dataset(dataset_file)
        print(f"Loaded {len(X)} examples from dataset")
        
        extractor.train(X, y)
        print("✓ Model trained successfully!")
        
        # حفظ النموذج
        extractor.save_model(args.model)
        print(f"✓ Model saved to {args.model}")
        
        print(f"\n{'='*60}")
        print("Training completed successfully!")
        print(f"{'='*60}")
        print(f"\nYou can now use the model with:")
        print(f"  python main.py <input> --ml-model {args.model}")
        
    except Exception as e:
        print(f"Error during training: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()

