import os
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

# --- Classes ---

class GameRoom:
    def __init__(self, p1_uid, p2_uid):
        self.players = [p1_uid, p2_uid]
        self.board = [None] * 9
        self.turn = p1_uid
        self.active = True

class ConnectionManager:
    def __init__(self):
        self.active_connections: dict[str, WebSocket] = {}
        self.rooms: dict[str, GameRoom] = {}

    async def connect(self, uid: str, websocket: WebSocket):
        await websocket.accept()
        self.active_connections[uid] = websocket
        
        # MySQL update
        update_user_online_status(uid, True)
        
        # Broadcast updated lobby to all
        await self.broadcast_lobby()

    async def disconnect(self, uid: str):
        if uid in self.active_connections:
            del self.active_connections[uid]
        
        # MySQL update
        update_user_online_status(uid, False)

        room_to_delete = None
        for room_id, room in self.rooms.items():
            if room.active and uid in room.players:
                winner_uid = room.players[0] if room.players[1] == uid else room.players[1]
                
                # Update Elo
                update_elo_forfeit(loser_uid=uid, winner_uid=winner_uid)
                
                room.active = False
                room_to_delete = room_id

                if winner_uid in self.active_connections:
                    await self.active_connections[winner_uid].send_json({
                        "type": "game_over",
                        "reason": "opponent_disconnected",
                        "winner": winner_uid
                    })
                break

        if room_to_delete:
            del self.rooms[room_to_delete]

        # Broadcast updated lobby to all
        await self.broadcast_lobby()

    async def broadcast_lobby(self):
        online_users = get_online_users()
        for connection in self.active_connections.values():
            await connection.send_json({
                "type": "lobby_update",
                "users": online_users
            })