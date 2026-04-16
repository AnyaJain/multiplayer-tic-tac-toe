import secrets
import os
from pymongo import MongoClient
from dotenv import load_dotenv
load_dotenv()

from utils.facial_recognition_module import find_closest_match, build_encodings_cache
from db import get_user_details
import mysql.connector

# ── MongoDB ───────────────────────────────────────────────────
mongo_client = MongoClient(os.getenv("connection_string"))
images_col   = mongo_client["ImgAssetStorage_DB"]["results"]

db_images = {doc["uid"]: doc["image_bytes"] for doc in images_col.find({}, {"uid": 1, "image_bytes": 1, "_id": 0})}
encodings_cache = build_encodings_cache(db_images)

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

    if find_closest_match is None:
        return None
    # Step 1: fetch all images from MongoDB
    db_images = {}
    for doc in images_col.find({}, {"uid": 1, "image_bytes": 1, "_id": 0}):
        db_images[doc["uid"]] = doc["image_bytes"]

    if not db_images:
        print("ERROR: No images found in database")
        return None
    
    print(f"Comparing against {len(db_images)} records...")

    # Step 2: call the black box
    matched_uid = find_closest_match(image_bytes, db_images)
    if matched_uid is None:
        print("No match found.")
        return None
    
    # Step 3: get user details from MySQL
    user_info = get_user_details(matched_uid)
    if user_info is None:
        print(f"UID {matched_uid} not found in MySQL.")
        return None

    print(f"Logged in: {user_info['name']} (UID={matched_uid}, ELO={user_info['elo_rating']})")
    # Step 4: mark online + create session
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
    if not token: # [EDIT] Added explicit null check
        return None
    return sessions.get(token)

