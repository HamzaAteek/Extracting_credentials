"""
محرك استخراج البيانات الحساسة باستخدام Regular Expressions المتقدمة
Advanced Extraction Engine using Complex Regular Expressions
"""

import re
from typing import List, Dict, Tuple
from dataclasses import dataclass


@dataclass
class CredentialMatch:
    """فئة لتخزين البيانات المستخرجة"""
    type: str  # username, password, email, etc.
    value: str
    context: str  # النص المحيط
    position: Tuple[int, int]  # (start, end)


class RegexExtractor:
    """محرك استخراج باستخدام Regular Expressions"""
    
    def __init__(self):
        # أنماط البحث عن أسماء المستخدمين
        self.username_patterns = [
            # user[name]?[:=]\s*[\w\-\.]+
            r'user(?:name)?\s*[:=]\s*["\']?([\w\-\.@]+)["\']?',
            # username\s*[:=]\s*['"]?[\w\-\.]+['"]?
            r'username\s*[:=]\s*["\']?([\w\-\.@]+)["\']?',
            # login\s*[:=]\s*...
            r'login\s*[:=]\s*["\']?([\w\-\.@]+)["\']?',
            # user\s*[:=]\s*...
            r'\buser\s*[:=]\s*["\']?([\w\-\.@]+)["\']?',
            # uname\s*[:=]\s*...
            r'uname\s*[:=]\s*["\']?([\w\-\.@]+)["\']?',
            # account\s*[:=]\s*...
            r'account\s*[:=]\s*["\']?([\w\-\.@]+)["\']?',
        ]
        
        # أنماط البحث عن كلمات المرور
        self.password_patterns = [
            # pass[word]?[:=]\s*[\S]+
            r'pass(?:word)?\s*[:=]\s*["\']?([^\s"\']+)["\']?',
            # password\s*[:=]\s*['"]?[^\s'"]+['"]?
            r'password\s*[:=]\s*["\']?([^\s"\']+)["\']?',
            # pwd\s*[:=]\s*...
            r'pwd\s*[:=]\s*["\']?([^\s"\']+)["\']?',
            # pass\s*[:=]\s*...
            r'\bpass\s*[:=]\s*["\']?([^\s"\']+)["\']?',
            # secret\s*[:=]\s*...
            r'secret\s*[:=]\s*["\']?([^\s"\']+)["\']?',
            # token\s*[:=]\s*...
            r'token\s*[:=]\s*["\']?([^\s"\']+)["\']?',
        ]
        
        # أنماط البحث عن البريد الإلكتروني
        self.email_patterns = [
            # [a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}
            r'([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})',
            # مع سياق username أو email
            r'(?:email|mail|e-mail)\s*[:=]\s*["\']?([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})["\']?',
        ]
        
        # أنماط إضافية للبيانات الحساسة
        self.api_key_patterns = [
            r'api[_-]?key\s*[:=]\s*["\']?([a-zA-Z0-9_\-]{20,})["\']?',
            r'apikey\s*[:=]\s*["\']?([a-zA-Z0-9_\-]{20,})["\']?',
        ]
        
        self.credit_card_patterns = [
            r'\b(?:\d{4}[-\s]?){3}\d{4}\b',  # Basic credit card pattern
        ]
        
        # تجميع جميع الأنماط
        self.all_patterns = {
            'username': self.username_patterns,
            'password': self.password_patterns,
            'email': self.email_patterns,
            'api_key': self.api_key_patterns,
            'credit_card': self.credit_card_patterns,
        }
    
    def extract(self, text: str, context_window: int = 50) -> List[CredentialMatch]:
        """
        استخراج جميع البيانات الحساسة من النص
        
        Args:
            text: النص المراد البحث فيه
            context_window: عدد الأحرف قبل وبعد النتيجة لإظهار السياق
            
        Returns:
            قائمة من CredentialMatch
        """
        matches = []
        
        for cred_type, patterns in self.all_patterns.items():
            for pattern in patterns:
                # البحث مع flags للتعامل مع multiline وcase-insensitive
                regex = re.compile(pattern, re.IGNORECASE | re.MULTILINE)
                
                for match in regex.finditer(text):
                    value = match.group(1) if match.groups() else match.group(0)
                    start, end = match.span()
                    
                    # استخراج السياق
                    context_start = max(0, start - context_window)
                    context_end = min(len(text), end + context_window)
                    context = text[context_start:context_end]
                    
                    matches.append(CredentialMatch(
                        type=cred_type,
                        value=value,
                        context=context,
                        position=(start, end)
                    ))
        
        # إزالة التكرارات (نفس القيمة في نفس الموضع)
        unique_matches = []
        seen = set()
        for match in matches:
            key = (match.type, match.value, match.position)
            if key not in seen:
                seen.add(key)
                unique_matches.append(match)
        
        return unique_matches
    
    def extract_credentials_pairs(self, text: str) -> List[Dict[str, str]]:
        """
        استخراج أزواج username:password من النص
        
        Args:
            text: النص المراد البحث فيه
            
        Returns:
            قائمة من القواميس تحتوي على username و password
        """
        credentials = []
        
        # نمط للبحث عن أزواج username:password متجاورة
        pair_patterns = [
            r'(?:user(?:name)?|login|user)\s*[:=]\s*["\']?([\w\-\.@]+)["\']?\s*[,;]?\s*pass(?:word)?\s*[:=]\s*["\']?([^\s"\']+)["\']?',
            r'pass(?:word)?\s*[:=]\s*["\']?([^\s"\']+)["\']?\s*[,;]?\s*(?:user(?:name)?|login|user)\s*[:=]\s*["\']?([\w\-\.@]+)["\']?',
        ]
        
        for pattern in pair_patterns:
            regex = re.compile(pattern, re.IGNORECASE | re.MULTILINE)
            for match in regex.finditer(text):
                groups = match.groups()
                if len(groups) >= 2:
                    # تحديد أي مجموعة هي username وأيها password
                    if 'user' in pattern.lower() or 'login' in pattern.lower():
                        username = groups[0]
                        password = groups[1]
                    else:
                        password = groups[0]
                        username = groups[1]
                    
                    credentials.append({
                        'username': username,
                        'password': password,
                        'context': text[max(0, match.start()-30):min(len(text), match.end()+30)]
                    })
        
        return credentials
    
    def extract_from_file(self, file_path: str) -> List[CredentialMatch]:
        """
        استخراج البيانات من ملف
        
        Args:
            file_path: مسار الملف
            
        Returns:
            قائمة من CredentialMatch
        """
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                text = f.read()
            return self.extract(text)
        except Exception as e:
            print(f"Error reading file: {e}")
            return []

