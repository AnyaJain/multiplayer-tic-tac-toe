import base64
from fastapi import FastAPI, Request, Response
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from utils import login_with_face, logout, get_uid_from_session

app = FastAPI()
app.mount("/static", StaticFiles(directory="frontend/static"), name="static")
templates = Jinja2Templates(directory="frontend")

# ── Request body model ────────────────────────────────────────
class LoginPayload(BaseModel):
    image: str   # base64 data-URL from the webcam

# ── Pages ─────────────────────────────────────────────────────
@app.get("/", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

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