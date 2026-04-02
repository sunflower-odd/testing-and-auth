from fastapi import FastAPI, HTTPException, Depends, Header
from pydantic import BaseModel
from datetime import datetime
import jwt

from sqlalchemy import create_engine, Column, String, Integer, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker, Session

DATABASE_URL = "postgresql://postgres:postgres@stroy_db:5432/stroy"
SECRET_KEY = "MY_SECRET_KEY"
ALGORITHM = "HS256"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

class MessageDB(Base):
    __tablename__ = "messages"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False)
    time = Column(DateTime, default=datetime.utcnow)
    message = Column(String, nullable=False)

Base.metadata.create_all(bind=engine)

app = FastAPI()

class MessageRequest(BaseModel):
    message: str

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_current_user(authorization: str = Header(...)):
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=400, detail="Invalid token header")
    token = authorization.split(" ")[1]
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload["user_id"]
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail='')
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=400, detail='')

@app.post("/post", status_code=201)
def create_post(request: MessageRequest, user_id: int = Depends(get_current_user), db: Session = Depends(get_db)):
    new_post = MessageDB(user_id=user_id, message=request.message)
    db.add(new_post)
    db.commit()
    return {}