#!/usr/bin//env python3

from sqlalchemy.orm import Session
from database_engine import engine
from sqlalchemy import insert, select
import requests
import models
import random

# put search path to parent dir
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent))

from backoffice.api.security import get_hashed_password


def init_db():
    # remove old tables
    models.Base.metadata.drop_all(bind=engine)
    # create tables
    models.Base.metadata.create_all(bind=engine)
    print("Tables verified/created!")


def add_default_entries():
    product_count_query_url = "http://localhost:5001/api/v1/products"
    product_count_query_response = requests.get(product_count_query_url)
    product_count = product_count_query_response.json()["count"]

    product_id_query_url = f"http://localhost:5001/api/v1/products?limit={product_count}"
    product_id_query_responde = requests.get(product_id_query_url)
    products = product_id_query_responde.json()["results"]
    product_ids = [int(product["id"]) for product in products]

    # add essential entries
    with Session(engine) as session:
        admin_branch = models.branch(
            name="admin"
            )
        session.add(admin_branch)
        admin_role = models.role(
            name="admin"
            )
        session.add(admin_role)
        common_role = models.role(
            name="common"
            )
        session.add(common_role)
        session.commit()

        new_user = models.user(
            username="admin",
            branch_id=admin_branch.id,
            role_id=admin_role.id,
            password=get_hashed_password("admin")
        )
        session.add(new_user)

        for product_id in product_ids:
            new_product = models.product(
                id=int(product_id)
                )
            session.add(new_product)

        session.commit()
        print("Default Entries created!")


def create_mock_entries():
    branch_locations = ["admin", "springvale", "sydenham", "bundoora", "keilor plains", "yarraville"]
    users = [{"username":"Dzirare", "branch_id":5, "password":"psswrd"},
            {"username":"Zdownie", "branch_id":2, "password":"PassWord"},
            {"username":"MissYasminSo", "branch_id":3, "password":"password"},
            {"username":"string", "branch_id":4, "password":"string"}]
    product_count_query_url = "http://localhost:5001/api/v1/products"
    product_count_query_response = requests.get(product_count_query_url)
    product_count = product_count_query_response.json()["count"]
    product_id_query_url = f"http://localhost:5001/api/v1/products?limit={product_count}"
    product_id_query_responde = requests.get(product_id_query_url)
    products = product_id_query_responde.json()["results"]
    product_ids = [int(product["id"]) for product in products]
    stocks = [
            {
                "branch_id": branch_id,
                "product_id": product_id,
                "quantity": random.randint(0, 100)
            }
            for branch_id in range(2, 7)
            for product_id in product_ids
        ]
    with Session(engine) as session:
        # load exsisting branches from db into a dict
        branches = {b.name: b for b in session.scalars(select(models.branch)).all()}
        for branch_name in branch_locations:
            if branch_name not in branches:
                new_branch = models.branch(
                    name=branch_name,
                )
                session.add(new_branch)

        # add users
        for user in users:
            new_user = models.user(
                username=user["username"],
                branch_id=user["branch_id"],
                password=get_hashed_password(user["password"])
            )
            session.add(new_user)

        # add stocks
        for stock in stocks:
            new_stock = models.stock(
                branch_id=stock["branch_id"],
                product_id=stock["product_id"],
                quantity=stock["quantity"]
            )
            session.add(new_stock)

        session.commit()
        print("Mock Entries created!")


if __name__ == "__main__":
    init_db()
    add_default_entries()
    create_mock_entries()
