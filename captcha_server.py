"""Local practice target: login form with CSRF token and captcha. Not for production."""
import secrets

from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response

app = FastAPI()
SESSIONS = {}  # session_id -> {"csrf": str, "captcha": str | None, "user": str | None}


def current(request: Request):
    return SESSIONS.get(request.cookies.get("session"))


@app.get("/login", response_class=HTMLResponse)
def login_page():
    sid, csrf = secrets.token_hex(16), secrets.token_hex(16)
    SESSIONS[sid] = {"csrf": csrf, "captcha": None, "user": None}
    page = HTMLResponse(f"""
    <form method="post" action="/login">
      <input type="hidden" name="csrf_token" value="{csrf}">
      <input name="username"> <input name="password" type="password">
      <img src="/captcha"> <input name="captcha">
      <button>Login</button>
    </form>""")
    page.set_cookie("session", sid, httponly=True)
    return page


@app.get("/captcha")
def captcha(request: Request):
    data = current(request)
    if data is None:
        return Response("No session", status_code=403)
    code = "".join(secrets.choice("ABCDEFGHJKLMNPQRSTUVWXYZ23456789") for _ in range(5))
    data["captcha"] = code
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="160" height="50">'
        '<rect width="160" height="50" fill="#eee"/>'
        f'<text x="20" y="34" font-size="26" letter-spacing="6">{code}</text></svg>'
    )
    return Response(svg, media_type="image/svg+xml", headers={"Cache-Control": "no-store"})


@app.post("/login")
def login(
    request: Request,
    csrf_token: str = Form(...),
    username: str = Form(...),
    password: str = Form(...),
    captcha: str = Form(...),
):
    data = current(request)
    if data is None or csrf_token != data["csrf"]:
        return HTMLResponse("Bad session or CSRF token", status_code=403)
    expected, data["captcha"] = data["captcha"], None  # each captcha works once
    if expected is None or captcha.strip().upper() != expected:
        return HTMLResponse("Wrong captcha", status_code=200)
    if (username, password) != ("test", "test"):
        return HTMLResponse("Wrong credentials", status_code=200)
    data["user"] = username
    return RedirectResponse("/", status_code=302)


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    data = current(request)
    if data and data["user"]:
        return "<a href='/logout'>Logout</a>"
    return "<a href='/login'>Login</a>"