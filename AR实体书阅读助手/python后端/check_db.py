
import sqlite3
import os

DB_PATH = 'ar_reading.db'

if __name__ == "__main__":
    if not os.path.exists(DB_PATH):
        print("Database file not found in current directory.")
        # Try finding it in the same dir as the script might be running
        current_dir_db = os.path.join(os.path.dirname(__file__), 'ar_reading.db') # unlikely to work with relative path execution if cwd is different
    
    # Try absolute path based on file tree info
    db_path = r'c:\Users\jion\OneDrive\桌面\AR实体书阅读助手\AR实体书阅读助手\python后端\ar_reading.db'
    
    if os.path.exists(db_path):
        print(f"Connecting to {db_path}")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        print("Tables:", tables)
        
        # Check columns of history or reading_history if they exist
        for table_name in ['history', 'reading_history']:
            if (table_name,) in tables:
                print(f"\nColumns in {table_name}:")
                cursor.execute(f"PRAGMA table_info({table_name})")
                columns = cursor.fetchall()
                for col in columns:
                    print(col)
        conn.close()
    else:
        print(f"Database not found at {db_path}")
