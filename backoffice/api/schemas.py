from pydantic import BaseModel, Field
from datetime import datetime


# Auth
class LoginRequest(BaseModel):
    username: str
    password: str


class AuthUserResponse(BaseModel):
    id: int
    username: str
    role_id: int
    branch_id: int


# Branch
class BranchResponse(BaseModel):
    id: int
    name: str


# Role
class RoleResponse(BaseModel):
    id: int
    name: str


# Stock
class StockResponse(BaseModel):
    id: int
    product_id: int
    branch_id: int
    quantity: int
    created_at: datetime
    last_updated: datetime


class StockCreate(BaseModel):
    product_id: int
    quantity: int = Field(ge=0)


class StockUpdate(BaseModel):
    quantity: int


# User
class UserResponse(BaseModel):
    id: int
    username: str
    role_id: int
    branch_id: int
    created_at: datetime
    last_updated: datetime


class UserCreate(BaseModel):
    username: str
    password: str
    branch_id: int
    role_id: int = 2


class UserUpdate(BaseModel):
    username: str | None = None
    role_id: int | None = None
    branch_id: int | None = None
    password: str | None = None
