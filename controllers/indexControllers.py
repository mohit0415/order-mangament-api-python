from fastapi import APIRouter
from db import database_models
from db.database_config import db_engine

router = APIRouter()

database_models.Base.metadata.create_all(bind=db_engine)


