import base64
from fastapi import FastAPI, Request, Response, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse

from pydantic import BaseModel
from utils.auth import login_with_face, logout, get_uid_from_session
import csv
import json # Only for the error handling
from db import insert_RelData
import logging

from lobby_classes import (
    ConnectionManager, 
    GameRoom,
    update_elo_normal, 
    update_elo_forfeit,
    check_winner
)
#just mantaining conventions of importing individual functions
from db import get_user_details

manager = ConnectionManager()

def seed_database():
    with open('batch_data.csv', mode='r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            insert_RelData(row)

app = FastAPI()
manager = ConnectionManager()
app.mount("/static", StaticFiles(directory="."), name="static")
templates = Jinja2Templates(directory=".")

print("In Main stuff has started!")

class LoginPayload(BaseModel):
    image: str   

@app.get("/", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse(request=request, name="login.html")

@app.post("/auth/login")
async def do_login(payload: LoginPayload, response: Response):
    raw_b64 = payload.image.split(",", 1)[-1]
    image_bytes = base64.b64decode(raw_b64)
    result = login_with_face(image_bytes)
    if result is None:
        return JSONResponse(status_code=401, content={"success": False, "detail": "Face not recognised."})
    response.set_cookie(key="session", value=result["token"], httponly=True, samesite="lax")
    return {"success": True, "name": result["name"], "uid": result["uid"], "elo_rating": result["elo"]}

@app.post("/auth/logout")
async def do_logout(request: Request, response: Response):
    token = request.cookies.get("session")
    if token:
        logout(token)
    response.delete_cookie("session")
    return {"success": True}

@app.get("/lobby")
async def lobby_page(request: Request):
    token = request.cookies.get("session")
    uid = get_uid_from_session(token)
    if uid is None:
        return RedirectResponse(url="/")
    return templates.TemplateResponse(request=request, name="lobby.html")

# [ADDED] API endpoint to get current user info
@app.get("/api/me")
async def get_current_user(request: Request):
    token = request.cookies.get("session")
    uid = get_uid_from_session(token)
    if uid is None:
        return JSONResponse(status_code=401, content={"error": "Not authenticated"})
    
    from db import get_user_details
    user = get_user_details(uid)
    if not user:
        return JSONResponse(status_code=404, content={"error": "User not found"})
    
    return {
        "uid": uid,
        "name": user['name'],
        "elo_rating": user['elo_rating']
    }

# [ADDED] API endpoint for global leaderboard
@app.get("/api/leaderboard")
async def get_leaderboard():
    import mysql.connector
    import os
    
    conn = mysql.connector.connect(
        host=os.getenv('mysql_host'),
        user=os.getenv('mysql_user'),
        password=os.getenv('mysql_password'),
        database=os.getenv('mysql_database')
    )
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT uid, name, elo_rating, is_online FROM users ORDER BY elo_rating DESC")
    users = cursor.fetchall()
    cursor.close()
    conn.close()
    
    return users

# so this rets all the online players for the cards to challenge
@app.get("/api/online-players")
async def get_ppl():
    import mysql.connector
    import os
    
    conn = mysql.connector.connect(
        host=os.getenv('mysql_host'),
        user=os.getenv('mysql_user'),
        password=os.getenv('mysql_password'),
        database=os.getenv('mysql_database')
    )
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT uid, name, elo_rating, is_online FROM users WHERE is_online = TRUE ORDER BY elo_rating DESC")
    users = cursor.fetchall()
    cursor.close()
    conn.close()
    
    return [{'uid':player['uid'], 'name':player['name'], 'elo_rating':player['elo_rating']} 
            for player in users]

@app.websocket("/ws/{uid}")
async def websocket_endpoint(websocket: WebSocket, uid: str):
    await manager.connect(uid, websocket)
    try:
        while True:
            try:
                data = await websocket.receive_json()
                action = data.get("action")

                if action == "challenge":
                    target_uid = data.get("target_uid")
                    if target_uid in manager.active_connections:
                        try: # [CHANGE] Wrapped DB call in try-except to prevent silent failures
                            challenger = get_user_details(uid)
                            challenger_name = challenger.get('name', 'Player') if challenger else "Player"
                        except Exception as db_err: # [CHANGE] Added fallback if database fails
                            logging.error(f"DB Error fetching challenger: {db_err}")
                            challenger_name = "Player"
                            
                        await manager.active_connections[target_uid].send_json({
                            "type": "challenge_received",
                            "from_uid": uid,
                            "from_name": challenger_name
                        })

                elif action == "accept":
                    challenger_uid = data.get("challenger_uid")
                    if challenger_uid in manager.active_connections:
                        # [FIX] Properly instantiate the room
                        room = GameRoom(challenger_uid, uid)
                        manager.rooms[room.room_id] = room 
                        
                        start_payload = {
                            "type": "match_start",
                            "room_id": room.room_id,
                            "p1_uid": challenger_uid,
                            "p2_uid": uid,
                            "turn": challenger_uid
                        }
                        await manager.active_connections[challenger_uid].send_json(start_payload)
                        await manager.active_connections[uid].send_json(start_payload)

                elif action == "decline":
                    challenger_uid = data.get("challenger_uid")
                    if challenger_uid in manager.active_connections:
                        try: # [CHANGE] Wrapped DB call in try-except
                            decliner = get_user_details(uid)
                            decliner_name = decliner.get('name', 'Player') if decliner else "Player"
                        except Exception as db_err: # [CHANGE] Added fallback if database fails
                            logging.error(f"DB Error fetching decliner: {db_err}")
                            decliner_name = "Player"

                        await manager.active_connections[challenger_uid].send_json({
                            "type": "challenge_declined",
                            "from_uid": uid,
                            "from_name": decliner_name
                        })

                elif action == "move":
                    room_id = data.get("room_id")
                    cell = data.get("cell")
                    if room_id in manager.rooms:
                        room = manager.rooms[room_id]
                        # Only allow moves if room is active, it's the player's turn, and cell is empty
                        if room.active and str(room.turn) == str(uid) and room.board[cell] is None:
                            room.board[cell] = uid
                            winner = check_winner(room.board)
                            
                            if winner:
                                try: # [CHANGE] Wrapped DB ELO updates in try-except to ensure state atomicity
                                    if winner == "Draw":
                                        update_elo_normal(room.players[0], room.players[1], 0.5)
                                    else:
                                        p1_score = 1.0 if winner == room.players[0] else 0.0
                                        update_elo_normal(room.players[0], room.players[1], p1_score)
                                    room.active = False # [CHANGE] Moved room deactivation AFTER successful DB update
                                except Exception as db_err: # [CHANGE] Handle DB errors safely
                                    logging.error(f"Failed to update ELO: {db_err}")
                                    room.active = False 

                                for p in room.players:
                                    if p in manager.active_connections:
                                        await manager.active_connections[p].send_json({
                                            "type": "game_over",
                                            "winner": winner,
                                            "board": room.board
                                        })
                            else:
                                # Switch turns
                                room.turn = room.players[1] if str(room.turn) == str(room.players[0]) else room.players[0]
                                for p in room.players:
                                    if p in manager.active_connections:
                                        await manager.active_connections[p].send_json({
                                            "type": "board_update",
                                            "board": room.board,
                                            "turn": room.turn
                                        })

                elif action == "forfeit":
                    room_id = data.get("room_id")
                    if room_id in manager.rooms:
                        room = manager.rooms[room_id]
                        if room.active and uid in room.players:
                            winner_uid = room.players[1] if room.players[0] == uid else room.players[0]
                            try: # [CHANGE] Wrapped DB ELO update in try-except
                                update_elo_forfeit(uid, winner_uid)
                            except Exception as db_err: # [CHANGE] Handle DB error safely
                                logging.error(f"Failed to update forfeit ELO: {db_err}")
                            
                            room.active = False
                            for p in room.players:
                                if p in manager.active_connections:
                                    await manager.active_connections[p].send_json({
                                        "type": "game_over",
                                        "winner": winner_uid,
                                        "board": room.board,
                                        "reason": "forfeit"
                                    })
                            manager.rooms.pop(room_id, None) 
                            # [CHANGE] Used .pop() instead of del to prevent KeyError on duplicate rapid requests
            
            except json.JSONDecodeError: # [CHANGE] Catch malformed JSON explicitly to avoid catching it in general Exception block
                logging.warning(f"Received invalid JSON from user {uid}")
            except RuntimeError as re: # [CHANGE] Explicitly catch Starlette's dead socket RuntimeError
                if 'Cannot call "receive"' in str(re):
                    break # [CHANGE] Break out of the loop if the socket is already dead to prevent infinite spam
                logging.error(f"WebSocket processing runtime error: {re}", exc_info=True)
            except Exception as e:
                logging.error(f"WebSocket processing error: {e}", exc_info=True)

    finally:
        # [CHANGE] Added auto-forfeit logic upon user disconnect
        rooms_to_remove = []
        
        # [CHANGE] Safely iterate over rooms to find any active game involving this user
        for room_id, room in manager.rooms.items():
            if getattr(room, 'active', False) and uid in room.players:
                winner_uid = room.players[1] if room.players[0] == uid else room.players[0]
                
                # [CHANGE] Apply forfeit penalties
                try:
                    update_elo_forfeit(uid, winner_uid)
                except Exception as db_err:
                    logging.error(f"Failed to update ELO on disconnect forfeit: {db_err}")
                
                room.active = False
                rooms_to_remove.append(room_id)
                
                # [CHANGE] Notify the opponent that they won due to a disconnect
                if winner_uid in manager.active_connections:
                    try:
                        await manager.active_connections[winner_uid].send_json({
                            "type": "game_over",
                            "winner": winner_uid,
                            "board": room.board,
                            "reason": "opponent_disconnected"
                        })
                    except Exception as send_err:
                        logging.error(f"Failed to send disconnect win state to {winner_uid}: {send_err}")

        # [CHANGE] Safely remove finished rooms outside the main iteration loop
        for r_id in rooms_to_remove:
            manager.rooms.pop(r_id, None)

        await manager.disconnect(uid)