from datetime import datetime
from sqlalchemy import String, Text, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship, DeclarativeBase

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    role: Mapped[str] = mapped_column(String(10), nullable=False, default="common")
    branch_id:Mapped[int] = mapped_column(ForeignKey("branches.id"), nullable=False)
    password: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    deleted_at: Mapped[datetime] = mapped_column(nullable=True)

    branch: Mapped['Branch'] = relationship(back_populates="users")

class Branch(Base):
    __tablename__ = "branches"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)

    users: Mapped[list["User"]] = relationship(back_populates="branch")
    stocks: Mapped[list["Stock"]] = relationship(back_populates="branch")

class Stock(Base):
    __tablename__ = "stocks"

    branch_id: Mapped[int] = mapped_column(ForeignKey("branches.id"), primary_key=True, nullable=False)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"), primary_key=True, nullable=False)
    quantity: Mapped[int] = mapped_column(nullable=False)
    last_updated: Mapped[datetime] = mapped_column(server_default=func.now())

    branch: Mapped['Branch'] = relationship(back_populates="stocks")
    products: Mapped[list["Product"]] = relationship(back_populates="stocks")

class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True, nullable=False, autoincrement=False)

    stocks: Mapped[list["Stock"]] = relationship(back_populates="products")
