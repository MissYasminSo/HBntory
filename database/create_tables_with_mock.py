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
            branch=admin_branch,
            password=get_hashed_password("verysecrurepassword???")
        )
        session.add(new_user)
        session.commit()
        print("Default Entries created!")

def create_mock_entries():
    branch_locations = ["admin", "springvale", "sydenham", "bundoora", "keilor plains", "yarraville"]
    users = [{"username":"Dzirare", "role_id":1, "branch":"admin", "password":"psswrd"},
            {"username":"Zdownie", "role_id":2, "branch":"bundoora", "password":"PassWord"},
            {"username":"MissYasminSo", "role_id":2, "branch":"sydenham", "password":"password"}]
    product_ids = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
    stocks = [{"branch":"sydenham", "product":1, "quantity":10},
              {"branch":"sydenham", "product":0, "quantity":20},
              {"branch":"keilor plains", "product":6, "quantity":60},
              {"branch":"yarraville", "product":6, "quantity":30}]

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
                role_id=user["role_id"],
                branch=branches[user["branch"]],
                password=get_hashed_password(user["password"])
            )
            session.add(new_user)

        # add product_ids
        for product_id in product_ids:
            new_product_id = models.Product(
                id=product_id
            )
            session.add(new_product_id)

        # add stocks
        for stock in stocks:
            new_stock = models.Stock(
                branch=branches[stock["branch"]],
                product_id=stock["product"],
                quantity=stock["quantity"]
            )
            session.add(new_stock)

        session.commit()
        print("Mock Entries created!")


if __name__ == "__main__":
    init_db()
    add_default_entries()
    create_mock_entries()
