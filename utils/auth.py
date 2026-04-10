import base64
import secrets
from pymongo import MongoClient
import mysql.connector
from facial_recognition_module import find_closest_match

# ── DB connections ────────────────────────────────────────────
mongo_client = MongoClient("mongodb://localhost:27017")
images_col   = mongo_client["arena_assets"]["profile_images"]

def get_mysql():
    return mysql.connector.connect(
        host     = "localhost",
        user     = "root",
        password = "",
        database = "arena"
    )

# ── Session store (simple in-memory dict) ────────────────────
sessions = {}   # { token: uid }

# ── Main auth function ────────────────────────────────────────
def login_with_face(image_data: bytes) -> dict | None:
    """
    1. Fetch all profile images from MongoDB
    2. Call find_closest_match
    3. If match found, confirm uid exists in MySQL
    4. Mark user online, create session
    Returns session token + user info, or None if no match.
    """

    # Step 1: fetch all images from MongoDB as { uid: image_data }
    db_images = {}
    for doc in images_col.find({}, {"uid": 1, "image_data": 1, "_id": 0}):
        db_images[doc["uid"]] = doc["image_data"]

    # Step 2: call the black box
    matched_uid = find_closest_match(image_data, db_images)
    if matched_uid is None:
        return None

    # Step 3: confirm user exists in MySQL
    conn   = get_mysql()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT uid, name, elo_rating FROM users WHERE uid = %s", (matched_uid,))
    user = cursor.fetchone()

    if user is None:
        cursor.close()
        conn.close()
        return None

    # Step 4: mark online + create session token
    cursor.execute("UPDATE users SET is_online = TRUE WHERE uid = %s", (matched_uid,))
    conn.commit()
    cursor.close()
    conn.close()

    token = secrets.token_urlsafe(32)
    sessions[token] = matched_uid

    return {
        "token": token,
        "uid":   user["uid"],
        "name":  user["name"],
        "elo":   user["elo_rating"]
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