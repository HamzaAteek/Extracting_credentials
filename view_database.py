"""
عرض النتائج من قاعدة البيانات
View extraction results from database
"""

import argparse
from database import ExtractionDatabase
from datetime import datetime


def format_timestamp(timestamp_str: str) -> str:
    """تنسيق الطابع الزمني للعرض"""
    try:
        dt = datetime.fromisoformat(timestamp_str)
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    except:
        return timestamp_str


def show_session_details(db: ExtractionDatabase, session_id: int):
    """عرض تفاصيل جلسة"""
    session = db.get_session(session_id)
    if not session:
        print(f"Session {session_id} not found.")
        return
    
    print("\n" + "="*60)
    print(f"Session Details (ID: {session_id})")
    print("="*60)
    print(f"Timestamp: {format_timestamp(session['timestamp'])}")
    print(f"Input Type: {session['input_type']}")
    print(f"Input Source: {session['input_source']}")
    print(f"Method: {session['method']}")
    print(f"Total Matches: {session['total_matches']}")
    print(f"Created At: {format_timestamp(session['created_at'])}")
    
    # عرض الإحصائيات
    stats = db.get_statistics(session_id)
    if stats:
        print("\nStatistics:")
        print(f"  Usernames: {stats['username_count']}")
        print(f"  Passwords: {stats['password_count']}")
        print(f"  Emails: {stats['email_count']}")
        print(f"  API Keys: {stats['api_key_count']}")
        print(f"  Tokens: {stats['token_count']}")
        print(f"  Credit Cards: {stats['credit_card_count']}")
    
    # عرض النتائج
    results = db.get_session_results(session_id)
    if results:
        print(f"\nResults ({len(results)} items):")
        print("-" * 60)
        for i, result in enumerate(results, 1):
            print(f"\n{i}. Type: {result['credential_type']}")
            print(f"   Value: {result['value']}")
            if result['context']:
                context = result['context'][:50] + ('...' if len(result['context']) > 50 else '')
                print(f"   Context: {context}")
            print(f"   Method: {result['extraction_method']}")
            print(f"   Created: {format_timestamp(result['created_at'])}")
    
    print("="*60 + "\n")


def main():
    """الدالة الرئيسية"""
    parser = argparse.ArgumentParser(
        description='View extraction results from database',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        '--db-path',
        default='extraction_results.db',
        help='Path to database file (default: extraction_results.db)'
    )
    
    parser.add_argument(
        '--list',
        action='store_true',
        help='List all sessions'
    )
    
    parser.add_argument(
        '--session',
        type=int,
        help='Show details of specific session ID'
    )
    
    parser.add_argument(
        '--stats',
        action='store_true',
        help='Show database statistics'
    )
    
    parser.add_argument(
        '--search',
        help='Search for results by credential type or value pattern'
    )
    
    parser.add_argument(
        '--type',
        help='Filter by credential type (username, password, email, etc.)'
    )
    
    parser.add_argument(
        '--limit',
        type=int,
        default=20,
        help='Limit number of results (default: 20)'
    )
    
    parser.add_argument(
        '--delete',
        type=int,
        help='Delete session by ID'
    )
    
    args = parser.parse_args()
    
    db = ExtractionDatabase(db_path=args.db_path)
    
    # حذف جلسة
    if args.delete:
        if db.delete_session(args.delete):
            print(f"✓ Session {args.delete} deleted successfully.")
        else:
            print(f"✗ Failed to delete session {args.delete}.")
        return
    
    # عرض الإحصائيات
    if args.stats:
        stats = db.get_database_stats()
        print("\n" + "="*60)
        print("Database Statistics")
        print("="*60)
        print(f"Total Sessions: {stats['total_sessions']}")
        print(f"Total Results: {stats['total_results']}")
        print("\nResults by Type:")
        for cred_type, count in sorted(stats['type_statistics'].items()):
            print(f"  {cred_type}: {count}")
        print("="*60 + "\n")
        return
    
    # عرض تفاصيل جلسة
    if args.session:
        show_session_details(db, args.session)
        return
    
    # البحث
    if args.search:
        results = db.search_results(
            credential_type=args.type,
            value_pattern=args.search,
            limit=args.limit
        )
        
        print("\n" + "="*60)
        print(f"Search Results (found {len(results)} items)")
        print("="*60)
        
        for i, result in enumerate(results, 1):
            print(f"\n{i}. Type: {result['credential_type']}")
            print(f"   Value: {result['value']}")
            print(f"   Session ID: {result['session_id']}")
            if result['context']:
                context = result['context'][:50] + ('...' if len(result['context']) > 50 else '')
                print(f"   Context: {context}")
            print(f"   Created: {format_timestamp(result['created_at'])}")
        
        print("="*60 + "\n")
        return
    
    # عرض قائمة الجلسات
    if args.list or not any([args.session, args.stats, args.search]):
        sessions = db.get_all_sessions(limit=args.limit)
        
        print("\n" + "="*60)
        print(f"Sessions (showing {len(sessions)} of {db.get_database_stats()['total_sessions']})")
        print("="*60)
        
        if not sessions:
            print("No sessions found.")
        else:
            for session in sessions:
                print(f"\nSession ID: {session['id']}")
                print(f"  Timestamp: {format_timestamp(session['timestamp'])}")
                print(f"  Type: {session['input_type']} | Source: {session['input_source'][:50]}")
                print(f"  Method: {session['method']} | Matches: {session['total_matches']}")
                print(f"  Use --session {session['id']} to view details")
        
        print("="*60 + "\n")


if __name__ == '__main__':
    main()

