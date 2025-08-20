# utils/auth.py
from functools import wraps
from flask import request, jsonify
from jose import jwt, JWTError
from datetime import datetime, timedelta, timezone

SECRET = "dev-secret-change-me"
ALGO = "HS256"
EXPIRES_MIN = 60

def encode_customer_token(customer_id: int):
    # use timezone-aware UTC and numeric timestamps (no warnings, widely compatible)
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(customer_id),                           # <-- make sub a STRING
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=EXPIRES_MIN)).timestamp()),
    }
    return jwt.encode(payload, SECRET, algorithm=ALGO)

def token_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        auth = request.headers.get("Authorization", "")
        if not auth:
            return jsonify({"message": "Missing Authorization header"}), 401

        # Accept both "Bearer <token>" and "<token>"
        token = auth.split(" ", 1)[1] if " " in auth else auth

        try:
            payload = jwt.decode(token, SECRET, algorithms=[ALGO])
            customer_id_raw = payload.get("sub")
            if customer_id_raw is None:
                return jsonify({"message": "Invalid token (sub missing)"}), 401
            customer_id = int(customer_id_raw)  # <-- back to int for your handlers
        except JWTError:
            return jsonify({"message": "Invalid or expired token"}), 401

        return fn(customer_id=customer_id, *args, **kwargs)
    return wrapper
