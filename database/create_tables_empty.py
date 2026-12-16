#!/usr/bin//env python3

from sqlalchemy.orm import Session
from database_engine import engine
from sqlalchemy import insert, select
import requests
import models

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
        common_branch = models.branch(
            name="common"
            )
        session.add(common_branch)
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


if __name__ == "__main__":
    init_db()
    add_default_entries()
