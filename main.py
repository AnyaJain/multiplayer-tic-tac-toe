import base64
from fastapi import FastAPI, Request, Response
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse

from pydantic import BaseModel
from utils.auth import login_with_face, logout, get_uid_from_session
import csv
from db import insert_RelData

from fastapi import WebSocket, WebSocketDisconnect
from lobby_classes import ConnectionManager

def seed_database():
    with open('batch_data.csv', mode='r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            # This uses your existing function to push CSV rows into MySQL
            insert_RelData(row)

app = FastAPI()
manager = ConnectionManager()
app.mount("/static", StaticFiles(directory="."), name="static")
templates = Jinja2Templates(directory=".")
# ── Request body model ────────────────────────────────────────
class LoginPayload(BaseModel):
    image: str   # base64 data-URL from the webcam

# ── Pages ─────────────────────────────────────────────────────
@app.get("/", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse(request=request, name="login.html")

# ── Auth endpoints ────────────────────────────────────────────
@app.post("/auth/login")
async def do_login(payload: LoginPayload, response: Response):
    # Strip the data-URL prefix ("data:image/jpeg;base64,...")
    raw_b64 = payload.image.split(",", 1)[-1]
    image_bytes = base64.b64decode(raw_b64)

    result = login_with_face(image_bytes)

    if result is None:
        return JSONResponse(status_code=401, content={"success": False, "detail": "Face not recognised."})

    # Set session cookie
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
    # if uid doesn't match, or doesn't exist you can't go to lobby.
    # redirect to login.
    return templates.TemplateResponse(request=request, name="lobby.html")

@app.websocket("/ws/{uid}")
async def websocket_endpoint(websocket: WebSocket, uid: str):
    await manager.connect(uid, websocket)
    try:
        while True:
            data = await websocket.receive_json()
            # Client actions and game state updates will be routed here
    except WebSocketDisconnect:
        await manager.disconnect(uid)