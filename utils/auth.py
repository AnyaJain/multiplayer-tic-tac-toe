import secrets
import os
from pymongo import MongoClient
from dotenv import load_dotenv
load_dotenv()

from utils.facial_recognition_module import find_closest_match, build_encodings_cache
from db import get_user_details
import mysql.connector

print("AUTH.py has STARTED")
# ── MongoDB ───────────────────────────────────────────────────
mongo_client = MongoClient(os.getenv("connection_string"))
images_col   = mongo_client["ImgAssetStorage_DB"]["results"]

def remove_duplicate_images():
    print("Scanning for duplicate UIDs...")
    
    seen_uids = set()
    duplicate_ids = []

    # Only fetch _id and uid to save memory and speed up the query
    for doc in images_col.find({}, {"_id": 1, "uid": 1}):
        uid = doc.get("uid")
        
        if uid in seen_uids:
            # If we already have this UID, mark this specific document's _id for deletion
            duplicate_ids.append(doc["_id"])
        else:
            # First time seeing this UID, add it to our set to keep it
            seen_uids.add(uid)

    if not duplicate_ids:
        print("No duplicates found. Database is clean.")
        return

    print(f"Found {len(duplicate_ids)} duplicate images. Deleting...")
    
    # Delete all identified duplicates in a single batch query
    result = images_col.delete_many({"_id": {"$in": duplicate_ids}})
    
    print(f"Successfully deleted {result.deleted_count} duplicate records.")
    print(f"Total unique UIDs remaining: {len(seen_uids)}")

# Run the cleanup
remove_duplicate_images()

# ── Pre-compute encodings once at startup ─────────────────────
print("REALLLLLLLY LENGTHY WAIT COMING")
db_images = {}
for count, doc in enumerate(images_col.find({}, {"uid": 1, "image_bytes": 1, "_id": 0}), start=1):
    db_images[doc["uid"]] = doc["image_bytes"]
    if count % 10 == 0:
        print(f"Saved {count} images...")
print("IMAGES SAVED; BUILDING CACHE")
encodings_cache = build_encodings_cache(db_images)
print("CACHE BUILT")

# ── MySQL ─────────────────────────────────────────────────────
def get_mysql():
    return mysql.connector.connect(
        host     = os.getenv("mysql_host"),
        user     = os.getenv("mysql_user"),
        password = os.getenv("mysql_password"),
        database = os.getenv("mysql_database")
    )

# ── Session store ─────────────────────────────────────────────
sessions = {}

def login_with_face(image_bytes: bytes) -> dict | None:

    # Step 1: call the black box with the pre-built cache
    print(f"Comparing against {len(encodings_cache)} records...")
    matched_uid = find_closest_match(image_bytes, encodings_cache)
    if matched_uid is None:
        print("No match found.")
        return None

    # Step 2: get user details from MySQL
    user_info = get_user_details(matched_uid)
    if user_info is None:
        print(f"UID {matched_uid} not found in MySQL.")
        return None
    print(f"Logged in: {user_info['name']} (UID={matched_uid}, ELO={user_info['elo_rating']})")

    # Step 3: mark online + create session
    conn   = get_mysql()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET is_online = TRUE WHERE uid = %s", (matched_uid,))
    conn.commit()
    cursor.close()
    conn.close()

    token = secrets.token_urlsafe(32)
    sessions[token] = matched_uid

    return {
        "token": token,
        "uid":   matched_uid,
        "name":  user_info["name"],
        "elo":   user_info["elo_rating"]
    }


def logout(token: str):
    uid = sessions.pop(token, None)
    if uid:
        conn   = get_mysql()
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET is_online = FALSE WHERE uid = %s", (uid,))
        conn.commit()
        cursor.close()
        conn.close()


def get_uid_from_session(token: str) -> str | None:
    return sessions.get(token)