from pydantic import BaseModel


class LoginRequest(BaseModel):
    username: str
    password: str


class userCreate(BaseModel):
    username: str
    password: str
    branch_id: int
    role_id: int = 2


class userUpdate(BaseModel):
    username: str | None = None
    role_id: int | None = None
    branch_id: int | None = None
    password: str | None = None


class stockCreate(BaseModel):
    branch_id: int
    product_id: int
    quantity: int


class stockUpdate(BaseModel):
    quantity: int
