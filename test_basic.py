"""
اختبارات أساسية للنظام
Basic tests for the extraction system
"""

import unittest
from regex_extractor import RegexExtractor
from ml_extractor import MLExtractor
from main import CredentialExtractionSystem


class TestRegexExtractor(unittest.TestCase):
    """اختبارات محرك Regular Expressions"""
    
    def setUp(self):
        self.extractor = RegexExtractor()
    
    def test_username_extraction(self):
        """اختبار استخراج أسماء المستخدمين"""
        text = "username: admin"
        matches = self.extractor.extract(text)
        self.assertGreater(len(matches), 0)
        self.assertEqual(matches[0].type, 'username')
        self.assertEqual(matches[0].value, 'admin')
    
    def test_password_extraction(self):
        """اختبار استخراج كلمات المرور"""
        text = "password: secret123"
        matches = self.extractor.extract(text)
        self.assertGreater(len(matches), 0)
        self.assertEqual(matches[0].type, 'password')
    
    def test_email_extraction(self):
        """اختبار استخراج البريد الإلكتروني"""
        text = "email: admin@example.com"
        matches = self.extractor.extract(text)
        self.assertGreater(len(matches), 0)
        self.assertEqual(matches[0].type, 'email')
        self.assertIn('@', matches[0].value)
    
    def test_credentials_pairs(self):
        """اختبار استخراج أزواج username:password"""
        text = "user=admin password=secret123"
        pairs = self.extractor.extract_credentials_pairs(text)
        self.assertGreater(len(pairs), 0)
        self.assertIn('username', pairs[0])
        self.assertIn('password', pairs[0])


class TestMLExtractor(unittest.TestCase):
    """اختبارات محرك Machine Learning"""
    
    def setUp(self):
        self.extractor = MLExtractor()
    
    def test_model_initialization(self):
        """اختبار تهيئة النموذج"""
        self.assertIsNotNone(self.extractor.vectorizer)
        self.assertIsNotNone(self.extractor.classifier)
        self.assertFalse(self.extractor.is_trained)
    
    def test_training(self):
        """اختبار تدريب النموذج"""
        X = [
            "username: admin password: secret",
            "user=test pass=test123",
            "This is normal text",
            "Regular content here",
        ]
        y = ['username', 'username', 'normal', 'normal']
        
        self.extractor.train(X, y)
        self.assertTrue(self.extractor.is_trained)
    
    def test_prediction(self):
        """اختبار التنبؤ"""
        X = [
            "username: admin password: secret",
            "This is normal text",
        ]
        y = ['username', 'normal']
        
        self.extractor.train(X, y)
        prediction = self.extractor.predict_label("username: test")
        self.assertIn(prediction, ['username', 'normal'])


class TestCredentialExtractionSystem(unittest.TestCase):
    """اختبارات النظام الكامل"""
    
    def setUp(self):
        self.system = CredentialExtractionSystem(use_ml=False)
    
    def test_regex_extraction(self):
        """اختبار الاستخراج باستخدام regex"""
        text = "username: admin password: secret123"
        matches = self.system.extract(text, method='regex')
        self.assertGreater(len(matches), 0)
    
    def test_format_results_text(self):
        """اختبار تنسيق النتائج كنص"""
        text = "username: admin"
        matches = self.system.extract(text, method='regex')
        results = self.system.format_results(matches, format='text')
        self.assertIsInstance(results, str)
        self.assertIn('username', results.lower())
    
    def test_format_results_json(self):
        """اختبار تنسيق النتائج كـ JSON"""
        text = "username: admin"
        matches = self.system.extract(text, method='regex')
        results = self.system.format_results(matches, format='json')
        self.assertIsInstance(results, str)
        self.assertIn('username', results)


def run_tests():
    """تشغيل جميع الاختبارات"""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    suite.addTests(loader.loadTestsFromTestCase(TestRegexExtractor))
    suite.addTests(loader.loadTestsFromTestCase(TestMLExtractor))
    suite.addTests(loader.loadTestsFromTestCase(TestCredentialExtractionSystem))
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()


if __name__ == '__main__':
    print("Running basic tests...")
    print("=" * 60)
    success = run_tests()
    print("=" * 60)
    if success:
        print("✓ All tests passed!")
    else:
        print("✗ Some tests failed!")
    exit(0 if success else 1)

