#!/usr/bin/python3

from database_engine import engine
import models

def init_db():
    models.Base.metadata.create_all(bind=engine)
    print("Tables verified/created!")

if __name__ == "__main__":
    init_db()

