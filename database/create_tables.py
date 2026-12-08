#!/usr/bin/python3

from sqlalchemy.orm import Session
from database_engine import engine
import models 

def init_db():
    models.Base.metadata.create_all(bind=engine)
    print("Tables verified/created!")

def add_default_entries():
    branch_locations = ["Springvale", "Sydenham", "Bundoora", "Keilor Plains", "Yarraville"]
    
    with Session(engine) as session:
        admin_branch = models.Branch(
            id=1,
            name="Admin",
        )

        session.add(admin_branch)

        for branch_name in branch_locations:
            new_branch = models.Branch(
                name=branch_name,
            )
            session.add(new_branch)

        session.commit()

if __name__ == "__main__":
    init_db()
    add_default_entries()
