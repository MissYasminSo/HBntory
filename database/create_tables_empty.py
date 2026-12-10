#!/usr/bin//env python3

from sqlalchemy.orm import Session
from database_engine import engine
from sqlalchemy import insert, select
import models

# put search path to parent dir
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent))
from backoffice.security import get_hashed_password


def init_db():
    # remove old tables
    models.Base.metadata.drop_all(bind=engine)
    # create tables
    models.Base.metadata.create_all(bind=engine)
    print("Tables verified/created!")


def add_default_entries():
    # add essential entries
    with Session(engine) as session:
        admin_branch = models.Branch(name="admin")
        session.add(admin_branch)
        admin_role = models.Role(name="admin")
        session.add(admin_role)
        common_role = models.Role(name="common")
        session.add(common_role)
        session.commit()

        new_user = models.User(
            username="admin",
            role_id=1,
            branch_id=admin_branch.id,
            password=get_hashed_password("verysecrurepassword???")
        )
        session.add(new_user)
        session.commit()
        print("Default Entries created!")


if __name__ == "__main__":
    init_db()
    add_default_entries()
