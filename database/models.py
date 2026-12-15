from datetime import datetime
from sqlalchemy import DateTime, String, Text, ForeignKey, func, UniqueConstraint, null
from sqlalchemy.orm import Mapped, mapped_column, relationship, DeclarativeBase, validates, object_session

class Base(DeclarativeBase):
    pass

class user(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    role_id: Mapped[int] = mapped_column(ForeignKey("roles.id"), nullable=False, default=2)
    branch_id:Mapped[int] = mapped_column(ForeignKey("branches.id"), nullable=False)
    password: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_updated: Mapped[datetime] = mapped_column(server_default=func.now(), nullable=False, onupdate=func.now())

    branch: Mapped['branch'] = relationship(back_populates="users")
    role: Mapped['role'] = relationship(back_populates="users")
    sessions: Mapped[list["user_session"]] = relationship(back_populates="user", cascade="all, delete-orphan", passive_deletes=True)

class user_session(Base):
    __tablename__ = "sessions"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"),index=True, nullable=False)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    created_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    user: Mapped["user"] = relationship(back_populates="sessions")

class role(Base):
    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)

    users: Mapped[list["user"]] = relationship(back_populates="role")

class branch(Base):
    __tablename__ = "branches"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)

    users: Mapped[list["user"]] = relationship(back_populates="branch")
    stocks: Mapped[list["stock"]] = relationship(back_populates="branch")

class stock(Base):
    __tablename__ = "stocks"

    __table_args__ = (
        UniqueConstraint("branch_id", "product_id"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    branch_id: Mapped[int] = mapped_column(ForeignKey("branches.id"), nullable=False)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"), nullable=False)
    quantity: Mapped[int] = mapped_column(nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    last_updated: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False, onupdate=func.now())
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    branch: Mapped['branch'] = relationship(back_populates="stocks")
    products: Mapped[list["product"]] = relationship(back_populates="stocks")

    @validates("quantity")
    def validate_stock_quantity(self, key, stock_quantity):
        if not isinstance(stock_quantity, int):
            raise ValueError("stock quantity must be an integer")
        if stock_quantity < 0:
            raise ValueError("stock cannot be less than 0")
        return stock_quantity

    @validates("branch_id")
    def validate_branch_id(self, key, branch_id):
        session = object_session(self)
        if session is not None:
            branch = session.get(branch, branch_id)
            if branch is None:
                raise ValueError("branch does not exist")
        return branch_id

    @validates("product_id")
    def validate_product_id(self, key, product_id):
        session = object_session(self)
        if session is not None:
            product = session.get(product, product_id)
            if product is None:
                raise ValueError("product does not exist")
        return product_id

class product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True, nullable=False, autoincrement=False)

    stocks: Mapped[list["stock"]] = relationship(back_populates="products")
