"""
إدارة قاعدة البيانات لتخزين النتائج
Database management for storing extraction results
"""

import sqlite3
import json
from datetime import datetime
from typing import List, Optional, Dict, Any
from pathlib import Path
from regex_extractor import CredentialMatch


class ExtractionDatabase:
    """فئة لإدارة قاعدة بيانات النتائج"""
    
    def __init__(self, db_path: str = "extraction_results.db"):
        """
        تهيئة قاعدة البيانات
        
        Args:
            db_path: مسار ملف قاعدة البيانات
        """
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """إنشاء جداول قاعدة البيانات إذا لم تكن موجودة"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # جدول الجلسات (Sessions)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                input_type TEXT NOT NULL,
                input_source TEXT NOT NULL,
                method TEXT NOT NULL,
                total_matches INTEGER DEFAULT 0,
                created_at TEXT NOT NULL
            )
        ''')
        
        # جدول النتائج (Results)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL,
                credential_type TEXT NOT NULL,
                value TEXT NOT NULL,
                context TEXT,
                position_start INTEGER,
                position_end INTEGER,
                extraction_method TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (session_id) REFERENCES sessions(id)
            )
        ''')
        
        # جدول الإحصائيات (Statistics)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS statistics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL,
                username_count INTEGER DEFAULT 0,
                password_count INTEGER DEFAULT 0,
                email_count INTEGER DEFAULT 0,
                api_key_count INTEGER DEFAULT 0,
                token_count INTEGER DEFAULT 0,
                credit_card_count INTEGER DEFAULT 0,
                created_at TEXT NOT NULL,
                FOREIGN KEY (session_id) REFERENCES sessions(id)
            )
        ''')
        
        # إنشاء فهارس لتحسين الأداء
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_session_timestamp 
            ON sessions(timestamp)
        ''')
        
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_result_session 
            ON results(session_id)
        ''')
        
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_result_type 
            ON results(credential_type)
        ''')
        
        conn.commit()
        conn.close()
    
    def create_session(self, input_type: str, input_source: str, method: str) -> int:
        """
        إنشاء جلسة جديدة
        
        Args:
            input_type: نوع الإدخال ('text' أو 'file')
            input_source: المصدر (النص أو مسار الملف)
            method: طريقة الاستخراج ('regex', 'ml', 'both')
            
        Returns:
            معرف الجلسة (session_id)
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        timestamp = datetime.now().isoformat()
        
        cursor.execute('''
            INSERT INTO sessions (timestamp, input_type, input_source, method, created_at)
            VALUES (?, ?, ?, ?, ?)
        ''', (timestamp, input_type, input_source, method, timestamp))
        
        session_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return session_id
    
    def save_results(self, session_id: int, matches: List[CredentialMatch], method: str):
        """
        حفظ النتائج في قاعدة البيانات
        
        Args:
            session_id: معرف الجلسة
            matches: قائمة النتائج
            method: طريقة الاستخراج
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        timestamp = datetime.now().isoformat()
        
        # حفظ كل نتيجة
        for match in matches:
            cursor.execute('''
                INSERT INTO results 
                (session_id, credential_type, value, context, position_start, position_end, extraction_method, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                session_id,
                match.type,
                match.value,
                match.context,
                match.position[0] if match.position else None,
                match.position[1] if match.position else None,
                method,
                timestamp
            ))
        
        # تحديث عدد النتائج في الجلسة
        cursor.execute('''
            UPDATE sessions 
            SET total_matches = ? 
            WHERE id = ?
        ''', (len(matches), session_id))
        
        # حفظ الإحصائيات
        stats = self._calculate_statistics(matches)
        cursor.execute('''
            INSERT INTO statistics 
            (session_id, username_count, password_count, email_count, api_key_count, token_count, credit_card_count, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            session_id,
            stats.get('username', 0),
            stats.get('password', 0),
            stats.get('email', 0),
            stats.get('api_key', 0),
            stats.get('token', 0),
            stats.get('credit_card', 0),
            timestamp
        ))
        
        conn.commit()
        conn.close()
    
    def _calculate_statistics(self, matches: List[CredentialMatch]) -> Dict[str, int]:
        """حساب الإحصائيات من النتائج"""
        stats = {
            'username': 0,
            'password': 0,
            'email': 0,
            'api_key': 0,
            'token': 0,
            'credit_card': 0
        }
        
        for match in matches:
            if match.type in stats:
                stats[match.type] += 1
        
        return stats
    
    def get_session(self, session_id: int) -> Optional[Dict[str, Any]]:
        """
        الحصول على معلومات جلسة
        
        Args:
            session_id: معرف الجلسة
            
        Returns:
            معلومات الجلسة أو None
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM sessions WHERE id = ?', (session_id,))
        row = cursor.fetchone()
        
        conn.close()
        
        if row:
            return dict(row)
        return None
    
    def get_session_results(self, session_id: int) -> List[Dict[str, Any]]:
        """
        الحصول على نتائج جلسة
        
        Args:
            session_id: معرف الجلسة
            
        Returns:
            قائمة النتائج
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM results WHERE session_id = ?', (session_id,))
        rows = cursor.fetchall()
        
        conn.close()
        
        return [dict(row) for row in rows]
    
    def get_all_sessions(self, limit: int = 100) -> List[Dict[str, Any]]:
        """
        الحصول على جميع الجلسات
        
        Args:
            limit: الحد الأقصى لعدد الجلسات
            
        Returns:
            قائمة الجلسات
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM sessions 
            ORDER BY timestamp DESC 
            LIMIT ?
        ''', (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def get_statistics(self, session_id: int) -> Optional[Dict[str, Any]]:
        """
        الحصول على إحصائيات جلسة
        
        Args:
            session_id: معرف الجلسة
            
        Returns:
            الإحصائيات أو None
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM statistics WHERE session_id = ?', (session_id,))
        row = cursor.fetchone()
        
        conn.close()
        
        if row:
            return dict(row)
        return None
    
    def search_results(self, credential_type: Optional[str] = None, 
                      value_pattern: Optional[str] = None,
                      limit: int = 100) -> List[Dict[str, Any]]:
        """
        البحث في النتائج
        
        Args:
            credential_type: نوع البيانات (اختياري)
            value_pattern: نمط البحث في القيمة (اختياري)
            limit: الحد الأقصى للنتائج
            
        Returns:
            قائمة النتائج المطابقة
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        query = 'SELECT * FROM results WHERE 1=1'
        params = []
        
        if credential_type:
            query += ' AND credential_type = ?'
            params.append(credential_type)
        
        if value_pattern:
            query += ' AND value LIKE ?'
            params.append(f'%{value_pattern}%')
        
        query += ' ORDER BY created_at DESC LIMIT ?'
        params.append(limit)
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        conn.close()
        
        return [dict(row) for row in rows]
    
    def delete_session(self, session_id: int) -> bool:
        """
        حذف جلسة ونتائجها
        
        Args:
            session_id: معرف الجلسة
            
        Returns:
            True إذا تم الحذف بنجاح
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # حذف الإحصائيات
            cursor.execute('DELETE FROM statistics WHERE session_id = ?', (session_id,))
            # حذف النتائج
            cursor.execute('DELETE FROM results WHERE session_id = ?', (session_id,))
            # حذف الجلسة
            cursor.execute('DELETE FROM sessions WHERE id = ?', (session_id,))
            
            conn.commit()
            conn.close()
            return True
        except Exception:
            conn.rollback()
            conn.close()
            return False
    
    def get_database_stats(self) -> Dict[str, Any]:
        """
        الحصول على إحصائيات قاعدة البيانات
        
        Returns:
            إحصائيات قاعدة البيانات
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # عدد الجلسات
        cursor.execute('SELECT COUNT(*) FROM sessions')
        total_sessions = cursor.fetchone()[0]
        
        # عدد النتائج
        cursor.execute('SELECT COUNT(*) FROM results')
        total_results = cursor.fetchone()[0]
        
        # إحصائيات حسب النوع
        cursor.execute('''
            SELECT credential_type, COUNT(*) 
            FROM results 
            GROUP BY credential_type
        ''')
        type_stats = dict(cursor.fetchall())
        
        conn.close()
        
        return {
            'total_sessions': total_sessions,
            'total_results': total_results,
            'type_statistics': type_stats
        }

