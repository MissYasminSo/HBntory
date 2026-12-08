import os
from dotenv import load_dotenv
from sqlalchemy import URL, create_engine

load_dotenv()

url = URL.create(
    drivername="postgresql+psycopg",
    username=os.environ["POSTGRES_USER"],
    password=os.environ["POSTGRES_PASSWORD"],
    host=os.environ.get("POSTGRES_HOST", "localhost"),
    port=int(os.environ.get("POSTGRES_PORT") or 5432),
    database=os.environ["POSTGRES_DB"],
)

engine = create_engine(url)

