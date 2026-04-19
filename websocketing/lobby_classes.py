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
        self.rooms: dict[str, GameRoom] = {}  # [CHANGE] Added type hint and initialization
        
    # [ADDED] Handle new WebSocket connection
    async def connect(self, uid: str, websocket: WebSocket):
        await websocket.accept()
        self.active_connections[uid] = websocket
        update_user_online_status(uid, True)  # Set user as online in MySQL
        await self.broadcast_lobby_update()  # Notify all users of lobby change
    
    # [ADDED] Handle WebSocket disconnection
    async def disconnect(self, uid: str):
        if uid in self.active_connections:
            del self.active_connections[uid]
        update_user_online_status(uid, False)  # Set user as offline in MySQL
        
        # Check if user was in an active game and forfeit
        for room_id, room in list(self.rooms.items()):
            if uid in room.players and room.active:
                # User disconnected mid-game - forfeit
                winner_uid = room.players[1] if room.players[0] == uid else room.players[0]
                update_elo_forfeit(uid, winner_uid)
                
                # Notify opponent
                if winner_uid in self.active_connections:
                    await self.active_connections[winner_uid].send_json({
                        "type": "game_over",
                        "winner": winner_uid,
                        "board": room.board,
                        "reason": "opponent_disconnect"
                    })
                
                # Remove room
                del self.rooms[room_id]
        
        await self.broadcast_lobby_update()  # Update lobby for remaining users
    
    # [ADDED] Send lobby update to all connected users
    async def broadcast_lobby_update(self):
        users = get_online_users()  # Fetch from MySQL
        
        # Convert to list of dicts for JSON serialization
        user_list = [
            {"uid": u["uid"], "name": u["name"], "elo_rating": u["elo_rating"]}
            for u in users
        ]
        
        # Send to all connected clients
        for uid, ws in list(self.active_connections.items()):
            try:
                await ws.send_json({
                    "type": "lobby_update",
                    "users": user_list
                })
            except Exception as e:
                print(f"Failed to send lobby update to {uid}: {e}")