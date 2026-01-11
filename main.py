"""
النظام الرئيسي لمحركات استخراج البيانات الحساسة
Main System for Advanced Credential Extraction Engines
"""

import argparse
import json
from typing import List, Optional
from pathlib import Path

from regex_extractor import RegexExtractor, CredentialMatch
from ml_extractor import MLExtractor
from database import ExtractionDatabase


class CredentialExtractionSystem:
    """نظام شامل يجمع بين محركي الاستخراج"""
    
    def __init__(self, use_ml: bool = True, ml_model_path: str = None, 
                 db_path: Optional[str] = None, save_to_db: bool = True):
        """
        تهيئة النظام
        
        Args:
            use_ml: استخدام Machine Learning
            ml_model_path: مسار النموذج المدرب (اختياري)
            db_path: مسار قاعدة البيانات (اختياري)
            save_to_db: حفظ النتائج في قاعدة البيانات (افتراضي: True)
        """
        self.regex_extractor = RegexExtractor()
        self.ml_extractor = None
        self.save_to_db = save_to_db
        
        # تهيئة قاعدة البيانات
        if save_to_db:
            self.db = ExtractionDatabase(db_path=db_path or "extraction_results.db")
        else:
            self.db = None
        
        if use_ml:
            self.ml_extractor = MLExtractor(model_path=ml_model_path)
            # التحقق من أن النموذج مدرب
            if not self.ml_extractor.is_trained:
                print("Warning: ML model is not trained. Use 'train_model.py' to train the model first.")
                print("ML extraction will be skipped. Use --no-ml to suppress this warning.")
    
    def extract(self, text: str, method: str = 'both', 
                input_source: Optional[str] = None) -> List[CredentialMatch]:
        """
        استخراج البيانات الحساسة من النص
        
        Args:
            text: النص المراد البحث فيه
            method: طريقة الاستخراج ('regex', 'ml', 'both')
            input_source: مصدر الإدخال (لحفظه في قاعدة البيانات)
            
        Returns:
            قائمة من CredentialMatch
        """
        all_matches = []
        
        if method in ['regex', 'both']:
            regex_matches = self.regex_extractor.extract(text)
            all_matches.extend(regex_matches)
            print(f"✓ Found {len(regex_matches)} results using Regular Expressions")
        
        if method in ['ml', 'both'] and self.ml_extractor:
            if self.ml_extractor.is_trained:
                ml_matches = self.ml_extractor.extract(text)
                all_matches.extend(ml_matches)
                print(f"✓ Found {len(ml_matches)} results using Machine Learning")
            else:
                print("⚠ ML model is not trained. Skipping ML extraction.")
        
        # إزالة التكرارات
        unique_matches = []
        seen = set()
        for match in all_matches:
            key = (match.type, match.value.lower())
            if key not in seen:
                seen.add(key)
                unique_matches.append(match)
        
        # حفظ النتائج في قاعدة البيانات
        if self.save_to_db and self.db and unique_matches:
            session_id = self.db.create_session(
                input_type='text',
                input_source=input_source or text[:100] + ('...' if len(text) > 100 else ''),
                method=method
            )
            self.db.save_results(session_id, unique_matches, method)
            print(f"✓ Results saved to database (Session ID: {session_id})")
        
        return unique_matches
    
    def extract_from_file(self, file_path: str, method: str = 'both') -> List[CredentialMatch]:
        """
        استخراج البيانات من ملف
        
        Args:
            file_path: مسار الملف
            method: طريقة الاستخراج
            
        Returns:
            قائمة من CredentialMatch
        """
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                text = f.read()
            
            matches = self.extract(text, method, input_source=file_path)
            
            # حفظ النتائج في قاعدة البيانات
            if self.save_to_db and self.db and matches:
                # إنشاء جلسة جديدة للملف
                session_id = self.db.create_session(
                    input_type='file',
                    input_source=file_path,
                    method=method
                )
                self.db.save_results(session_id, matches, method)
                print(f"✓ Results saved to database (Session ID: {session_id})")
            
            return matches
        except Exception as e:
            print(f"Error reading file: {e}")
            return []
    
    def format_results(self, matches: List[CredentialMatch], format: str = 'text') -> str:
        """
        تنسيق النتائج
        
        Args:
            matches: قائمة النتائج
            format: نوع التنسيق ('text', 'json', 'csv')
            
        Returns:
            النتائج المنسقة
        """
        if format == 'json':
            results = []
            for match in matches:
                results.append({
                    'type': match.type,
                    'value': match.value,
                    'context': match.context,
                    'position': match.position
                })
            return json.dumps(results, ensure_ascii=False, indent=2)
        
        elif format == 'csv':
            lines = ['Type,Value,Context,Position']
            for match in matches:
                context_clean = match.context.replace(',', ';').replace('\n', ' ')
                lines.append(f"{match.type},{match.value},{context_clean},{match.position}")
            return '\n'.join(lines)
        
        else:  # text
            if not matches:
                return "No sensitive data found."
            
            output = []
            output.append(f"\n{'='*60}")
            output.append(f"Results: Found {len(matches)} match(es)")
            output.append(f"{'='*60}\n")
            
            # تجميع النتائج حسب النوع
            by_type = {}
            for match in matches:
                if match.type not in by_type:
                    by_type[match.type] = []
                by_type[match.type].append(match)
            
            for cred_type, type_matches in by_type.items():
                output.append(f"\n[{cred_type.upper()}] ({len(type_matches)} match(es)):")
                output.append("-" * 60)
                for i, match in enumerate(type_matches, 1):
                    output.append(f"\n{i}. Value: {match.value}")
                    output.append(f"   Context: ...{match.context}...")
                    output.append(f"   Position: {match.position}")
            
            return '\n'.join(output)


def main():
    """الدالة الرئيسية"""
    parser = argparse.ArgumentParser(
        description='Advanced credential extraction engine for finding usernames and passwords',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        'input',
        help='Text or file path to analyze'
    )
    
    parser.add_argument(
        '-m', '--method',
        choices=['regex', 'ml', 'both'],
        default='both',
        help='Extraction method (default: both)'
    )
    
    parser.add_argument(
        '-o', '--output',
        help='Output file path (optional)'
    )
    
    parser.add_argument(
        '-f', '--format',
        choices=['text', 'json', 'csv'],
        default='text',
        help='Output format (default: text)'
    )
    
    parser.add_argument(
        '--no-ml',
        action='store_true',
        help='Do not use Machine Learning'
    )
    
    parser.add_argument(
        '--ml-model',
        help='Path to trained model (optional)'
    )
    
    parser.add_argument(
        '--db-path',
        default='extraction_results.db',
        help='Path to database file (default: extraction_results.db)'
    )
    
    parser.add_argument(
        '--no-db',
        action='store_true',
        help='Do not save results to database'
    )
    
    parser.add_argument(
        '--show-stats',
        action='store_true',
        help='Show database statistics'
    )
    
    args = parser.parse_args()
    
    # عرض إحصائيات قاعدة البيانات إذا طُلب
    if args.show_stats:
        db = ExtractionDatabase(db_path=args.db_path)
        stats = db.get_database_stats()
        print("\n" + "="*60)
        print("Database Statistics")
        print("="*60)
        print(f"Total Sessions: {stats['total_sessions']}")
        print(f"Total Results: {stats['total_results']}")
        print("\nResults by Type:")
        for cred_type, count in stats['type_statistics'].items():
            print(f"  {cred_type}: {count}")
        print("="*60 + "\n")
        return
    
    # إنشاء النظام
    system = CredentialExtractionSystem(
        use_ml=not args.no_ml,
        ml_model_path=args.ml_model,
        db_path=args.db_path,
        save_to_db=not args.no_db
    )
    
    # تحديد ما إذا كان الإدخال ملف أو نص
    input_path = Path(args.input)
    if input_path.exists() and input_path.is_file():
        print(f"Analyzing file: {args.input}")
        matches = system.extract_from_file(str(input_path), method=args.method)
    else:
        print("Analyzing text...")
        matches = system.extract(args.input, method=args.method, input_source=args.input)
    
    # تنسيق النتائج
    results = system.format_results(matches, format=args.format)
    
    # عرض أو حفظ النتائج
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(results)
        print(f"\n✓ Results saved to: {args.output}")
    else:
        print(results)


if __name__ == '__main__':
    main()

