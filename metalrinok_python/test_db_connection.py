#!/usr/bin/env python
"""
Test database connection script
Helps diagnose database connectivity issues
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from core.config_manager import get_config_manager
import pymysql

def test_connection():
    """Test database connection with detailed error reporting"""
    print("=" * 50)
    print("Database Connection Test")
    print("=" * 50)
    print()
    
    # Get configuration
    config = get_config_manager()
    db_config = config.get_database_config()
    
    print("Configuration from config.ini:")
    print(f"  Server: {db_config['host']}")
    print(f"  Port: {db_config['port']}")
    print(f"  Database: {db_config['database']}")
    print(f"  User: {db_config['user']}")
    password_display = "*" * len(db_config['password']) if db_config['password'] else "(empty)"
    print(f"  Password: {password_display}")
    print()
    
    # Test connection
    try:
        print("Attempting connection...")
        # Handle empty password - pass None if empty
        password = db_config['password'] if db_config['password'] else None
        connection = pymysql.connect(
            host=db_config['host'],
            port=db_config['port'],
            user=db_config['user'],
            password=password,
            database=db_config['database'],
            charset='utf8mb4'
        )
        
        print("✅ Connection successful!")
        
        # Test a simple query
        with connection.cursor() as cursor:
            cursor.execute("SELECT VERSION()")
            version = cursor.fetchone()
            print(f"✅ MySQL version: {version[0]}")
            
            cursor.execute("SELECT DATABASE()")
            current_db = cursor.fetchone()
            print(f"✅ Connected to database: {current_db[0]}")
        
        connection.close()
        print("\n✅ All tests passed!")
        return True
        
    except pymysql.err.OperationalError as e:
        error_code, error_msg = e.args
        print("\n❌ Connection failed!")
        print(f"   Error code: {error_code}")
        print(f"   Error message: {error_msg}")
        print()
        
        if error_code == 1045:
            print("💡 This is an authentication error.")
            print("   Possible causes:")
            print("   1. Wrong password in config.ini")
            print("   2. MySQL user 'root' doesn't exist or has different password")
            print("   3. Password is empty but MySQL requires one")
            print()
            print("   Solutions:")
            print("   1. Edit config.ini and set the correct Password")
            print("   2. Check MySQL root password:")
            print("      mysql -u root -p")
            print("   3. If password is empty, leave Password= in config.ini")
            
        elif error_code == 2003:
            print("💡 Cannot connect to MySQL server.")
            print("   Possible causes:")
            print("   1. MySQL server is not running")
            print("   2. Wrong host or port")
            print()
            print("   Solutions:")
            print("   1. Start MySQL server")
            print("   2. Check if MySQL is running:")
            print("      # macOS:")
            print("      brew services list")
            print("      # Linux:")
            print("      sudo systemctl status mysql")
            
        elif error_code == 1049:
            print("💡 Unknown database.")
            print(f"   Database '{db_config['database']}' does not exist.")
            print()
            print("   Solutions:")
            print(f"   1. Create the database: CREATE DATABASE {db_config['database']};")
            print("   2. Or update config.ini with an existing database name")
        
        return False
        
    except Exception as e:
        print(f"\n❌ Unexpected error: {str(e)}")
        return False

if __name__ == "__main__":
    success = test_connection()
    sys.exit(0 if success else 1)

