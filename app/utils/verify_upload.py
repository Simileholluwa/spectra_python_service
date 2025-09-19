from dotenv import load_dotenv
from fastapi import Header, HTTPException
import jwt, os

load_dotenv()
UPLOAD_SECRET = os.getenv("UPLOAD_SECRET", "change-me")
ALGORITHM = "HS256"

def verify_token(authorization: str = Header(...)):
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid auth header")
    token = authorization.split(" ")[1]
    try:
        payload = jwt.decode(token, UPLOAD_SECRET, algorithms=[ALGORITHM])
        return payload["sub"]
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidSignatureError:
        raise HTTPException(status_code=401, detail="Invalid signature")
    except jwt.DecodeError:
        raise HTTPException(status_code=401, detail="Decode error")
    except Exception as e:
        raise HTTPException(status_code=401, detail=f"{str(e)}")
