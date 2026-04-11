import base64
import secrets
import os
from pymongo import MongoClient
# import mysql.connector  <-- Keeping this commented out to prevent crashing

# ── DB connections ────────────────────────────────────────────
mongo_client = MongoClient(os.getenv("MONGO_URI", "mongodb://localhost:27017"))
images_col   = mongo_client["ImgAssetStorage_DB"]["results"]

from utils.facial_recognition_module import find_closest_match

# ── Session store ─────────────────────────────────────────────
sessions = {}

def login_with_face(image_bytes: bytes) -> dict | None:
    # 1. The original "Simple" fetch that worked for you
    print("You were called")
    db_images = {}
    for doc in images_col.find({}, {"uid": 1, "image_bytes": 1, "_id": 0}):
        # Direct assignment as it was when it worked
        db_images[doc["uid"]] = doc["image_bytes"]
    print("You got here")
    # 2. Call the black box
    print(f"Comparing against {len(db_images)} records...")
    matched_uid = find_closest_match(image_bytes, db_images)
    print("something happened")
    if matched_uid is None:
        print("No match found.")
        return None

    print(f"Match found: UID={matched_uid}")

    # 3. The "Mock" success (to avoid MySQL 401 errors)
    token = secrets.token_urlsafe(32)
    sessions[token] = matched_uid

    return {
        "token": token,
        "uid":   matched_uid,
        "name":  f"Student_{matched_uid}",
        "elo":   1200
    }

def logout(token: str):
    sessions.pop(token, None)

def get_uid_from_session(token: str) -> str | None:
    return sessions.get(token)

# import base64
# import secrets
# import os
# from pymongo import MongoClient
# import mysql.connector
# from utils.facial_recognition_module import find_closest_match

# # ── DB connections ────────────────────────────────────────────
# mongo_client = MongoClient(os.getenv("MONGO_URI", "mongodb://localhost:27017"))
# images_col   = mongo_client["ImgAssetStorage_DB"]["results"]

# def get_mysql():
#     return mysql.connector.connect(
#         host     = os.getenv("MYSQL_HOST", "localhost"),
#         user     = "root",
#         password = os.getenv("MYSQL_PASSWORD", ""),
#         database = "arena"
#     )

# # ── Session store ─────────────────────────────────────────────
# sessions = {}   # { token: uid }

# # ── Main auth function ────────────────────────────────────────
# def login_with_face(image_bytes: bytes) -> dict | None:
#     # Step 1: fetch all images from MongoDB as { uid: image_bytes }
    
#     # --- DEBUG START ---
#     print(f"DEBUG: Current DB: {images_col.database.name}")
#     print(f"DEBUG: Current Coll: {images_col.name}")
#     all_collections = images_col.database.list_collection_names()
#     print(f"DEBUG: Collections found in this DB: {all_collections}")
#     # --- DEBUG END ---

#     db_images = {}
#     for doc in images_col.find({}, {"uid": 1, "image_bytes": 1, "_id": 0}):
#         db_images[doc["uid"]] = doc["image_bytes"]

#     # Step 2: call the black box
#     matched_uid = find_closest_match(image_bytes, db_images)
#     if matched_uid is None:
#         return None

#     # Step 3: confirm user exists in MySQL
#     conn   = get_mysql()
#     cursor = conn.cursor(dictionary=True)
#     cursor.execute("SELECT uid, name, elo_rating FROM users WHERE uid = %s", (matched_uid,))
#     user   = cursor.fetchone()

#     if user is None:
#         cursor.close()
#         conn.close()
#         return None

#     # Step 4: mark online + create session token
#     cursor.execute("UPDATE users SET is_online = TRUE WHERE uid = %s", (matched_uid,))
#     conn.commit()
#     cursor.close()
#     conn.close()

#     token = secrets.token_urlsafe(32)
#     sessions[token] = matched_uid

#     return {
#         "token": token,
#         "uid":   user["uid"],
#         "name":  user["name"],
#         "elo":   user["elo_rating"]
#     }


# def logout(token: str):
#     uid = sessions.pop(token, None)
#     if uid:
#         conn   = get_mysql()
#         cursor = conn.cursor()
#         cursor.execute("UPDATE users SET is_online = FALSE WHERE uid = %s", (uid,))
#         conn.commit()
#         cursor.close()
#         conn.close()


# def get_uid_from_session(token: str) -> str | None:
#     return sessions.get(token)