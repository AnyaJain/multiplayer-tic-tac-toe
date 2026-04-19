"""
Testing utilities to verify database setup and connections
"""
import mysql.connector
from pymongo import MongoClient
from dotenv import load_dotenv
import os #used to read env variables


def test_mysql_connection():
    """Test MySQL connection and display users"""
    print("Testing MySQL connection...")
    try:
        conn = mysql.connector.connect(
            host=os.getenv('mysql_host'),
            user=os.getenv('mysql_user'),
            password=os.getenv('mysql_password'),
            database=os.getenv('mysql_database')
        )
        cursor = conn.cursor(dictionary=True)
        
        # Count users
        cursor.execute("SELECT COUNT(*) as count FROM users")
        count = cursor.fetchone()['count']
        print(f"✓ MySQL connected - {count} users in database")
        
        # Display sample users
        cursor.execute("SELECT uid, name, elo_rating, is_online FROM users LIMIT 5")
        users = cursor.fetchall()
        
        if users:
            print("\nSample users:")
            for user in users:
                status = "🟢 Online" if user['is_online'] else "⚫ Offline"
                print(f"  {user['uid']}: {user['name']} (Elo: {user['elo_rating']}) {status}")
        
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"✗ MySQL connection failed: {e}")
        return False


def test_mongodb_connection():
    """Test MongoDB connection and display image count"""
    print("\nTesting MongoDB connection...")
    try:
        connection_string=os.getenv("MONGO_URI")
        if not connection_string: #error handling
            raise ValueError("Connection string not set")
        
        client=MongoClient(connection_string)
        db = client['ImgAssetStorage_DB']
        collection = db['results']
        
        # Count images
        count = collection.count_documents({})
        print(f"✓ MongoDB connected - {count} profile images stored")
        
        # Display sample UIDs
        sample = list(collection.find({}, {'uid': 1}).limit(5))
        if sample:
            print("\nSample profile images:")
            for doc in sample:
                print(f"  {doc['uid']}")
        
        return True
        
    except Exception as e:
        print(f"✗ MongoDB connection failed: {e}")
        return False


def verify_data_consistency():
    """Verify MySQL and MongoDB have matching UIDs"""
    print("\nVerifying data consistency...")
    
    try:
        # Get UIDs from MySQL
        conn = mysql.connector.connect(
            host=os.getenv('mysql_host'),
            user=os.getenv('mysql_user'),
            password=os.getenv('mysql_password'),
            database=os.getenv('mysql_database')
        )
        cursor = conn.cursor()
        cursor.execute("SELECT uid FROM users")
        connection_string=os.getenv("MONGO_URI")
        mysql_uids = set([row[0] for row in cursor.fetchall()])
        cursor.close()
        conn.close()
        
        # Get UIDs from MongoDB
        client = MongoClient('mongodb://localhost:27017/')
        client=MongoClient(connection_string)
        db = client['ImgAssetStorage_DB']
        collection = db['results']
        mongo_uids = set([doc['uid'] for doc in collection.find({}, {'uid': 1})])
        
        # Compare
        mysql_only = mysql_uids - mongo_uids
        mongo_only = mongo_uids - mysql_uids
        common = mysql_uids & mongo_uids
        
        print(f"  Common UIDs: {len(common)}")
        
        if mysql_only:
            print(f"  ⚠️  In MySQL only: {len(mysql_only)}")
            for uid in list(mysql_only)[:5]:
                print(f"    - {uid}")
        
        if mongo_only:
            print(f"  ⚠️  In MongoDB only: {len(mongo_only)}")
            for uid in list(mongo_only)[:5]:
                print(f"    - {uid}")
        
        if not mysql_only and not mongo_only:
            print("  ✓ All UIDs match between databases")
            return True
        
        return False
        
    except Exception as e:
        print(f"✗ Verification failed: {e}")
        return False


def display_leaderboard():
    """Display current leaderboard"""
    print("\nCurrent Leaderboard:")
    print("-" * 50)
    
    try:
        conn = mysql.connector.connect(
            host=os.getenv('mysql_host'),
            user=os.getenv('mysql_user'),
            password=os.getenv('mysql_password'),
            database=os.getenv('mysql_database')
        )
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT uid, name, elo_rating 
            FROM users 
            ORDER BY elo_rating DESC 
            LIMIT 10
        """)
        
        for i, player in enumerate(cursor.fetchall(), 1):
            print(f"{i:2d}. {player['name']:20s} | Elo: {player['elo_rating']}")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"✗ Could not retrieve leaderboard: {e}")


def reset_online_status():
    """Reset all users to offline (useful after server crash)"""
    print("\nResetting all users to offline...")
    try:
        conn = mysql.connector.connect(
            host=os.getenv('mysql_host'),
            user=os.getenv('mysql_user'),
            password=os.getenv('mysql_password'),
            database=os.getenv('mysql_database')
        )
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET is_online = FALSE")
        affected = cursor.rowcount
        conn.commit()
        cursor.close()
        conn.close()
        print(f"✓ Reset {affected} users to offline status")
        return True
    except Exception as e:
        print(f"✗ Reset failed: {e}")
        return False


if __name__ == '__main__':
    print("=" * 50)
    print("Database Testing Utilities")
    print("=" * 50)
    print()
    
    mysql_ok = test_mysql_connection()
    mongo_ok = test_mongodb_connection()
    
    if mysql_ok and mongo_ok:
        verify_data_consistency()
        display_leaderboard()
        reset_online_status()
    
    print("\n" + "=" * 20)
