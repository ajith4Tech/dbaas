from pathlib import Path
import sys

_APP_DIR = Path(__file__).resolve().parent
_BACKEND_DIR = _APP_DIR.parent
for _path in (_BACKEND_DIR, _APP_DIR):
    _path_str = str(_path)
    if _path_str not in sys.path:
        sys.path.insert(0, _path_str)

from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy.orm import Session

from logging_config import get_logger
from create_resource import create_namespace
from db.database import get_db, init_db
from db.models import User, hash_password
from get_resources import list_namespaces as list_cluster_namespaces
from schemas import UserCreate, UserOut

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        init_db()
    except Exception:
        logger.exception(
            "Database init failed; user endpoints will not work until Postgres is reachable"
        )
    yield


app = FastAPI(lifespan=lifespan)


@app.post("/create-database")
def create_database(user_id: str = Query(..., min_length=1)):
    logger.info("Creating Kubernetes namespace for user_id=%s", user_id)
    create_namespace(user_id)
    return {"message": "Database namespace created", "user_id": user_id}


@app.get("/get-namespaces")
def get_namespaces():
    namespaces = list_cluster_namespaces()
    return {"message": "Namespaces listed", "namespaces": namespaces}


@app.get("/get-users", response_model=dict)
def get_users(db: Session = Depends(get_db)):
    users = db.query(User).all()
    return {
        "message": "Users listed",
        "users": [UserOut.model_validate(user).model_dump() for user in users],
    }


@app.post("/create-user")
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == user.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    db_user = User(
        name=user.name,
        email=user.email,
        password=hash_password(user.password),
    )
    db.add(db_user)
    try:
        db.commit()
        db.refresh(db_user)
    except Exception:
        db.rollback()
        logger.exception("Failed to create user email=%s", user.email)
        raise HTTPException(status_code=500, detail="Failed to create user")

    logger.info("Created user id=%s email=%s", db_user.id, db_user.email)
    return {
        "message": "User created",
        "user": UserOut.model_validate(db_user).model_dump(),
    }
