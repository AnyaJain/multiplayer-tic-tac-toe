import os
import uuid
import mysql.connector
from fastapi import WebSocket, WebSocketDisconnect
from db import MongDB # Assumed from your db.py

# --- Helper Database Functions ---

def update_user_online_status(uid: str, is_online: bool):
    conn = mysql.connector.connect(
        host=os.getenv('mysql_host'),
        user=os.getenv('mysql_user'),
        password=os.getenv('mysql_password'),
        database=os.getenv('mysql_database')
    )
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET is_online = %s WHERE uid = %s", (is_online, uid))
    conn.commit()
    cursor.close()
    conn.close()

def update_elo_forfeit(loser_uid: str, winner_uid: str):
    conn = mysql.connector.connect(
        host=os.getenv('mysql_host'),
        user=os.getenv('mysql_user'),
        password=os.getenv('mysql_password'),
        database=os.getenv('mysql_database')
    )
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT uid, elo_rating FROM users WHERE uid IN (%s, %s)", (loser_uid, winner_uid))
    users = {row['uid']: row['elo_rating'] for row in cursor.fetchall()}

    if len(users) == 2:
        r_loser = users[loser_uid]
        r_winner = users[winner_uid]

        e_winner = 1 / (1 + 10 ** ((r_loser - r_winner) / 400))
        e_loser = 1 / (1 + 10 ** ((r_winner - r_loser) / 400))

        k = 32
        new_winner_rating = round(r_winner + k * (1.0 - e_winner))
        new_loser_rating = round(r_loser + k * (0.0 - e_loser))

        cursor.execute("UPDATE users SET elo_rating = %s WHERE uid = %s", (new_winner_rating, winner_uid))
        cursor.execute("UPDATE users SET elo_rating = %s WHERE uid = %s", (new_loser_rating, loser_uid))
        conn.commit()

    cursor.close()
    conn.close()

def update_elo_normal(p1_uid: str, p2_uid: str, p1_score: float):
    conn = mysql.connector.connect(
        host=os.getenv('mysql_host'),
        user=os.getenv('mysql_user'),
        password=os.getenv('mysql_password'),
        database=os.getenv('mysql_database')
    )
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT uid, elo_rating FROM users WHERE uid IN (%s, %s)", (p1_uid, p2_uid))
    users = {row['uid']: row['elo_rating'] for row in cursor.fetchall()}

    if len(users) == 2:
        r_1 = users[p1_uid]
        r_2 = users[p2_uid]

        e_1 = 1 / (1 + 10 ** ((r_2 - r_1) / 400))
        e_2 = 1 / (1 + 10 ** ((r_1 - r_2) / 400))

        k = 32
        new_1 = round(r_1 + k * (p1_score - e_1))
        new_2 = round(r_2 + k * ((1.0 - p1_score) - e_2))

        cursor.execute("UPDATE users SET elo_rating = %s WHERE uid = %s", (new_1, p1_uid))
        cursor.execute("UPDATE users SET elo_rating = %s WHERE uid = %s", (new_2, p2_uid))
        conn.commit()

    cursor.close()
    conn.close()

def get_online_users():
    conn = mysql.connector.connect(
        host=os.getenv('mysql_host'),
        user=os.getenv('mysql_user'),
        password=os.getenv('mysql_password'),
        database=os.getenv('mysql_database')
    )
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT uid, name, elo_rating FROM users WHERE is_online = TRUE")
    users = cursor.fetchall()
    cursor.close()
    conn.close()
    return users

def check_winner(board):
    winning_combos = [
        (0, 1, 2), (3, 4, 5), (6, 7, 8),
        (0, 3, 6), (1, 4, 7), (2, 5, 8),
        (0, 4, 8), (2, 4, 6)
    ]
    for a, b, c in winning_combos:
        if board[a] and board[a] == board[b] == board[c]:
            return board[a] 
    if None not in board:
        return "Draw"
    return None

# --- Classes ---

class GameRoom:
    def __init__(self, p1_uid, p2_uid):
        self.room_id = str(uuid.uuid4())
        self.players = [p1_uid, p2_uid]
        self.board = [None] * 9
        self.turn = p1_uid
        self.active = True

class ConnectionManager:
    def __init__(self):
        self.active_connections: dict[str, WebSocket] = {}
        self.rooms: dict