import os

from fastapi import FastAPI, Depends, HTTPException, Body, Request, Form, status
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from database import Base, SessionLocal, engine
from models import User, Room
from schemas import UserCreate, Token
from auth import hash_password, verify_password, create_access_token
from websocket import router as websocket_router
from analytics import analytics_router
from dependencies import get_current_user, get_current_admin_user
from utils.export import export_messages_to_csv

app = FastAPI()

templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/signup")
def signup(user: UserCreate, db: Session = Depends(get_db)):
    username = user.username.strip()
    if not username:
        raise HTTPException(status_code=400, detail="Username is required")
    if db.query(User).filter(User.username == username).first():
        raise HTTPException(status_code=400, detail="Username already taken")
    new_user = User(username=username, password=hash_password(user.password), role="user")
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"id": new_user.id, "username": new_user.username, "role": new_user.role}

@app.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user or not verify_password(form_data.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = create_access_token({"sub": user.username, "role": user.role})
    return {"access_token": token, "token_type": "bearer"}

@app.post("/rooms")
def create_room(
    name: str = Body(..., embed=True, min_length=2, max_length=100),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    name = name.strip()
    if db.query(Room).filter(Room.name == name).first():
        raise HTTPException(status_code=409, detail="Room already exists")
    room = Room(name=name)
    db.add(room)
    db.commit()
    db.refresh(room)
    return {"id": room.id, "name": room.name}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.on_event("startup")
def initialize_database():
    Base.metadata.create_all(bind=engine)

@app.post("/signup-page")
def signup_page_post(
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db),
):
    try:
        signup(UserCreate(username=username, password=password), db)
    except HTTPException as exc:
        return RedirectResponse(f"/signup?error={exc.detail}", status_code=302)
    return RedirectResponse("/login", status_code=302)

@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/login", response_class=HTMLResponse)
def login_get(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.post("/token")
def login_post(
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(User.username == username).first()
    if not user or not verify_password(password, user.password):
        return RedirectResponse("/login?error=Invalid%20credentials", status_code=302)
    token = create_access_token({"sub": user.username, "role": user.role})
    response = RedirectResponse("/dashboard", status_code=302)
    response.set_cookie(
        "access_token",
        token,
        httponly=True,
        samesite="lax",
        secure=os.getenv("ENVIRONMENT", "development").lower() == "production",
        max_age=60 * 60,
    )
    return response

@app.get("/export/messages")
def export_csv(
    db: Session = Depends(get_db),
    _: dict = Depends(get_current_admin_user),
):
    return export_messages_to_csv(db)

@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request, current_user: dict = Depends(get_current_user)):
    return templates.TemplateResponse(
        "dashboard.html",
        {"request": request, "user": current_user["sub"], "role": current_user["role"]},
    )

@app.get("/logout")
def logout():
    response = RedirectResponse("/login", status_code=302)
    response.delete_cookie("access_token")
    return response

@app.get("/signup", response_class=HTMLResponse)
def signup_page(request: Request):
    return templates.TemplateResponse("signup.html", {"request": request})

app.include_router(websocket_router)
app.include_router(analytics_router)
