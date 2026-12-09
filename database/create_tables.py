#!/usr/bin//env python3

from sqlalchemy.orm import Session
from database_engine import engine
import models
from sqlalchemy import insert, select

def init_db():
    # remove old tables
    models.Base.metadata.drop_all(bind=engine)
    # create tables
    models.Base.metadata.create_all(bind=engine)
    print("Tables verified/created!")

def add_default_entries():
    # add essential entries
    with Session(engine) as session:
        admin_branch = models.Branch(
            name="Admin"
        )
        session.add(admin_branch)
        session.commit()
        print("Default Entries created!")

def create_mock_entries():
    branch_locations = ["Admin", "Springvale", "Sydenham", "Bundoora", "Keilor Plains", "Yarraville"]
    users = [
            {"username": "Dzirare","role": "Admin", "branch": "Admin", "password": "psswrd"},
            {"username": "Zdownie","role": "Common","branch": "Bundoora","password": "PassWord"},
            {"username":"YasminSo","role": "Common","branch": "Sydenham","password": "password"}]

    with Session(engine) as session:
        # load exsisting branches from db into a dict
        branches = {b.name: b for b in session.scalars(select(models.Branch)).all()}
        # add non exsistant branches
        for branch_name in branch_locations:
            if branch_name not in branches:
                new_branch = models.Branch(
                    name=branch_name,
                )
                session.add(new_branch)
                branches[branch_name]=new_branch

        # add users
        for user in users:
            new_user = models.User(
                username=user["username"],
                role=user["role"],
                branch=branches[user["branch"]],
                password=user["password"]
            )
            session.add(new_user)

        session.commit()
        print("Mock Entries created!")


if __name__ == "__main__":
    init_db()
    add_default_entries()
    create_mock_entries()
