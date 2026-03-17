from database_config import session

def session_handling_db():
    db = session()
    try:
        yield db
    finally:
        db.close()