from datetime import datetime
from sqlalchemy import String, Text, ForeignKey, func, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship, DeclarativeBase, validates, object_session

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    role_id: Mapped[int] = mapped_column(ForeignKey("roles.id"), nullable=False, default=2)
    branch_id:Mapped[int] = mapped_column(ForeignKey("branches.id"), nullable=False)
    password: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    deleted_at: Mapped[datetime] = mapped_column(nullable=True)
    last_updated: Mapped[datetime] = mapped_column(server_default=func.now())

    branch: Mapped['Branch'] = relationship(back_populates="users")
    role: Mapped['Role'] = relationship(back_populates="users")

class Role(Base):
    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)

    users: Mapped[list["User"]] = relationship(back_populates="role")

class Branch(Base):
    __tablename__ = "branches"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)

    users: Mapped[list["User"]] = relationship(back_populates="branch")
    stocks: Mapped[list["Stock"]] = relationship(back_populates="branch")

class Stock(Base):
    __tablename__ = "stocks"

    __table_args__ = (
        UniqueConstraint("branch_id", "product_id"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    branch_id: Mapped[int] = mapped_column(ForeignKey("branches.id"), nullable=False)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"), nullable=False)
    quantity: Mapped[int] = mapped_column(nullable=False)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    last_updated: Mapped[datetime] = mapped_column(server_default=func.now())
    deleted_at: Mapped[datetime] = mapped_column(nullable=True)

    branch: Mapped['Branch'] = relationship(back_populates="stocks")
    products: Mapped[list["Product"]] = relationship(back_populates="stocks")

    @validates("quantity")
    def validate_stock_quantity(self, key, stock_quantity):
        if not isinstance(stock_quantity, int):
            raise ValueError("Stock quantity must be an integer")
        if stock_quantity < 0:
            raise ValueError("Stock cannot be less than 0")
        return stock_quantity

    @validates("branch_id")
    def validate_branch_id(self, key, branch_id):
        session = object_session(self)
        if session is not None:
            branch = session.get(Branch, branch_id)
            if branch is None:
                raise ValueError("Branch does not exist")
        return branch_id

    @validates("product_id")
    def validate_product_id(self, key, product_id):
        session = object_session(self)
        if session is not None:
            product = session.get(Product, product_id)
            if product is None:
                raise ValueError("Product does not exist")
        return product_id

class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True, nullable=False, autoincrement=False)

    stocks: Mapped[list["Stock"]] = relationship(back_populates="products")
