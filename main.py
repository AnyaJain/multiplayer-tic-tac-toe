import base64
from fastapi import FastAPI, Request, Response, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse

from pydantic import BaseModel
from utils.auth import login_with_face, logout, get_uid_from_session
import csv
from db import insert_RelData

from lobby_classes import ConnectionManager, update_elo_normal, check_winner

def seed_database():
    with open('batch_data.csv', mode='r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            insert_RelData(row)

app = FastAPI()
manager = ConnectionManager()
app.mount("/static", StaticFiles(directory="."), name="static")
templates = Jinja2Templates(directory=".")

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

@app.websocket("/ws/{uid}")
async def websocket_endpoint(websocket: WebSocket, uid: str):
    await manager.connect(uid, websocket)
    try:
        while True:
            data = await websocket.receive_json()
            action = data.get("action")

            if action == "challenge":
                target_uid = data.get("target_uid")
                if target_uid in manager.active_connections:
                    # [CHANGE] Fetch challenger name from database for better UX
                    from db import get_user_details
                    challenger = get_user_details(uid)
                    await manager.active_connections[target_uid].send_json({
                        "type": "challenge_received",
                        "from_uid": uid,
                        "from_name": challenger['name'] if challenger else "Player"
                    })

            elif action == "accept":
                challenger_uid = data.get("challenger_uid")
                if challenger_uid in manager.active_connections:
                    room = __import__('lobby_classes').GameRoom(challenger_uid, uid)
                    manager.rooms[room.room_id] = room  # [CHANGE] Use room_id as key
                    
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
                    # [CHANGE] Send decliner's name for better notification
                    from db import get_user_details
                    decliner = get_user_details(uid)
                    await manager.active_connections[challenger_uid].send_json({
                        "type": "challenge_declined",
                        "from_uid": uid,
                        "from_name": decliner['name'] if decliner else "Player"
                    })

            elif action == "move":
                room_id = data.get("room_id")
                cell = data.get("cell")
                if room_id in manager.rooms:
                    room = manager.rooms[room_id]
                    if room.active and room.turn == uid and room.board[cell] is None:
                        room.board[cell] = uid
                        winner = check_winner(room.board)
                        
                        if winner:
                            room.active = False
                            if winner == "Draw":
                                update_elo_normal(room.players[0], room.players[1], 0.5)
                            else:
                                p1_score = 1.0 if winner == room.players[0] else 0.0
                                update_elo_normal(room.players[0], room.players[1], p1_score)
                            
                            for p in room.players:
                                if p in manager.active_connections:
                                    await manager.active_connections[p].send_json({
                                        "type": "game_over",
                                        "winner": winner,
                                        "board": room.board
                                    })
                        else:
                            room.turn = room.players[1] if room.turn == room.players[0] else room.players[0]
                            for p in room.players:
                                if p in manager.active_connections:
                                    await manager.active_connections[p].send_json({
                                        "type": "board_update",
                                        "board": room.board,
                                        "turn": room.turn
                                    })
            
            # [ADDED] Handle forfeit action
            elif action == "forfeit":
                room_id = data.get("room_id")
                if room_id in manager.rooms:
                    room = manager.rooms[room_id]
                    if room.active and uid in room.players:
                        winner_uid = room.players[1] if room.players[0] == uid else room.players[0]
                        update_elo_forfeit(uid, winner_uid)  # Loser, Winner
                        room.active = False
                        
                        # Notify both players
                        for p in room.players:
                            if p in manager.active_connections:
                                await manager.active_connections[p].send_json({
                                    "type": "game_over",
                                    "winner": winner_uid,
                                    "board": room.board,
                                    "reason": "forfeit"
                                })
                        
                        del manager.rooms[room_id]
                        
    except WebSocketDisconnect:
        await manager.disconnect(uid)