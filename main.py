from fastapi import FastAPI
app = FastAPI()

#user storage
users = {}
tokens = {}

#password security
import hashlib

def hash_password(password: str):
    return hashlib.sha256(password.encode()).hexdigest()

users["admin"] = {
    "password": hash_password("123"),
    "role": "admin"
}

#signup
@app.post("/signup")
def signup(username: str, password: str):

    if username in users:
        return {"error": "User already exists"}

    users[username] = {
        "password": hash_password(password),
        "role": "user"
    }

    return {"message": "User created"}

#login
@app.post("/login")
def login(username: str, password: str):

    user = users.get(username)

    if not user or user["password"] != hash_password(password):
        return {"error": "Invalid credentials"}

    token = hashlib.sha256((username + password).encode()).hexdigest()

    tokens[token] = username

    return {"token": token}

#Auth Check
def get_user(token: str):
    username = tokens.get(token)

    if not username:
        return None

    return users.get(username)


#storage (your "fake database")
prices = {}

#send data to my server
@app.post("/set-price")
def set_price(coin: str, price: float, token: str):

    user = get_user(token)

    if not user:
        return {"error": "Not authenticated"}
    
    if user["role"] != "admin":
        return {"error": "Not allowed"}

    prices[coin] = price
    return {
        "message": "price saved",
        "coin": coin,
        "price": price
    }

#get data from my server
@app.get("/price")
def get_price(coin: str, token: str):
    user = get_user(token)

    if not user:
        return {"error": "Not authenticated"}

    return {
        "coin": coin,
        "price": prices.get(coin, "not set")
    }
