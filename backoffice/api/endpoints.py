from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backoffice.api.routers import branches, roles, auth, users, stocks


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(roles.router)
app.include_router(branches.router)
app.include_router(stocks.router)
