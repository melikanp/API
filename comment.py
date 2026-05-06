'''from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import requests
import sqlite3
import hashlib

app = FastAPI()
auth = HTTPBearer()

#Database
conn = sqlite3.connect("app.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    username TEXT PRIMARY KEY,
    password TEXT
)
""")
conn.commit()

#Token System
fake_tokens = {}

def hash_password(password: str):
    return hashlib.sha256(password.encode()).hexdigest()

#Signup
@app.post("/signup")
def signup(username: str, password: str):
    cursor.execute("SELECT * FROM users WHERE username=?", (username,))
    if cursor.fetchone():
        raise HTTPException(status_code=400, detail="User already exists")

    cursor.execute(
        "INSERT INTO users VALUES (?, ?)",
        (username, hash_password(password))
    )
    conn.commit()

    return {"message": "User created successfully"}

#Login
@app.post("/login")
def login(username: str, password: str):
    cursor.execute(
        "SELECT password FROM users WHERE username=?",
        (username,)
    )
    user = cursor.fetchone()

    if not user or user[0] != hash_password(password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # simple token
    token = hashlib.sha256((username + password).encode()).hexdigest()
    fake_tokens[token] = username

    return {"token": token}

#Auth Check
def get_user(credentials: HTTPAuthorizationCredentials = Depends(auth)):
    token = credentials.credentials

    if token not in fake_tokens:
        raise HTTPException(status_code=401, detail="Invalid token")

    return fake_tokens[token]

#COINGECKO PRICE
@app.get("/price/btc")
def get_btc_price(user: str = Depends(get_user)):

    url = "https://api.coingecko.com/api/v3/simple/price"

    response = requests.get(url, params={
        "ids": "bitcoin,tether",
        "vs_currencies": "usd"
    })

    if not response.ok:
        raise HTTPException(status_code=500, detail="CoinGecko API failed")

    data = response.json()

    return {
        "user": user,
        "btc_usd": data["bitcoin"]["usd"],
        "usdt_usd": data["tether"]["usd"]
    }

#Heelth Check
@app.get("/")
def home():
    return {"message": "API is running"}'''