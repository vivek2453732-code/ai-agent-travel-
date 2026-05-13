import os
import jwt
from fastapi import HTTPException, Security, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from datetime import datetime, timedelta

INTERNAL_API_SECRET = os.getenv("INTERNAL_API_SECRET", "super-secret-default-key-change-in-prod")
ALGORITHM = "HS256"

security = HTTPBearer()

def create_access_token(service_name: str) -> str:
    expire = datetime.utcnow() + timedelta(minutes=5)
    to_encode = {"sub": service_name, "exp": expire}
    encoded_jwt = jwt.encode(to_encode, INTERNAL_API_SECRET, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(credentials: HTTPAuthorizationCredentials = Security(security)):
    try:
        payload = jwt.decode(credentials.credentials, INTERNAL_API_SECRET, algorithms=[ALGORITHM])
        return payload.get("sub")
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")
