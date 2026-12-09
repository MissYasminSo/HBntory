#!/usr/bin/python3

from sqlalchemy.orm import Session
from database_engine import engine
import models 
from sqlalchemy import insert

def init_db():
    models.Base.metadata.create_all(bind=engine)
    print("Tables verified/created!")

def add_default_entries():
    branch_locations = ["Admin", "Springvale", "Sydenham", "Bundoora", "Keilor Plains", "Yarraville"]

    with Session(engine) as session:
        branches = []
        for branch_name in branch_locations:
            new_branch = models.Branch(
                name=branch_name,
            )
            session.add(new_branch)
            branches.append(new_branch)

        session.flush()
        branch_id = {b.name: b.id for b in branches}

        users = [
            {"username": "Dzirare","role": "Admin", "branch_id": branch_id["Admin"],"password": "psswrd"},
            {"username": "Zdownie","role": "Common","branch_id": branch_id["Bundoora"],"password": "PassWord"},
            {"username":"YasminSo","role": "Common","branch_id": branch_id["Sydenham"],"password": "password"}]
        
        session.execute(insert(models.User), users)

        session.commit()

if __name__ == "__main__":
    init_db()
    add_default_entries()
