# Tutorial 02: Replacing TXT Files with a Real Database

## Current State

Your project stores data in TXT files (JSON lines) in `data/`:

```
data/products.txt
data/orders.txt
```

Each line is a JSON object:
```json
{"id": "abc123", "name": "Widget", "quantity": 10}
```

## Step 1: Choose Your Database

### Option A: SQLAlchemy (PostgreSQL, MySQL, SQLite)

```bash
pip install sqlalchemy psycopg2-binary  # PostgreSQL
# or
pip install sqlalchemy                   # SQLite (no driver needed)
```

### Option B: Django ORM

```bash
pip install django
```

### Option C: MongoDB

```bash
pip install pymongo
```

## Step 2: Create a New Adapter

Create a new file in `infrastructure/outgoing/`. Example with SQLAlchemy:

```python
# infrastructure/outgoing/product_sqlalchemy_repository.py

from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import Column, String, Integer
from sqlalchemy.orm import DeclarativeBase
from rage_business_core.core_types.result import Result
from rage_business_core.interfaces.repository_port import Page
from domain.entities.product import Product
import math


# SQLAlchemy model (table definition)
class Base(DeclarativeBase):
    pass


class ProductModel(Base):
    __tablename__ = "products"
    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    # Add more columns matching your entity fields


class ProductSQLAlchemyRepository:
    """SQLAlchemy repository for Product."""

    def __init__(self, session: Session):
        self._session = session

    def get(self, id: str) -> Result[Optional[Product], str]:
        try:
            row = self._session.query(ProductModel).filter_by(id=id).first()
            if row is None:
                return Result.ok(None)
            return Result.ok(Product(id=row.id, name=row.name))
        except Exception as e:
            return Result.err(str(e))

    def save(self, entity: Product) -> Result[Product, str]:
        try:
            existing = self._session.query(ProductModel).filter_by(id=entity.id).first()
            if existing:
                existing.name = entity.name
            else:
                model = ProductModel(id=entity.id, name=entity.name)
                self._session.add(model)
            self._session.commit()
            return Result.ok(entity)
        except Exception as e:
            self._session.rollback()
            return Result.err(str(e))

    def delete(self, id: str) -> Result[bool, str]:
        try:
            row = self._session.query(ProductModel).filter_by(id=id).first()
            if row is None:
                return Result.err(f"Product {id} not found")
            self._session.delete(row)
            self._session.commit()
            return Result.ok(True)
        except Exception as e:
            self._session.rollback()
            return Result.err(str(e))

    def get_all(self) -> Result[List[Product], str]:
        try:
            rows = self._session.query(ProductModel).all()
            return Result.ok([Product(id=r.id, name=r.name) for r in rows])
        except Exception as e:
            return Result.err(str(e))

    def find_by(self, **criteria) -> Result[List[Product], str]:
        try:
            query = self._session.query(ProductModel)
            for key, value in criteria.items():
                query = query.filter(getattr(ProductModel, key) == value)
            rows = query.all()
            return Result.ok([Product(id=r.id, name=r.name) for r in rows])
        except Exception as e:
            return Result.err(str(e))

    def find_paginated(self, page: int = 1, page_size: int = 20, **criteria) -> Result[Page, str]:
        try:
            query = self._session.query(ProductModel)
            for key, value in criteria.items():
                query = query.filter(getattr(ProductModel, key) == value)
            total = query.count()
            rows = query.offset((page - 1) * page_size).limit(page_size).all()
            items = [Product(id=r.id, name=r.name) for r in rows]
            return Result.ok(Page(
                items=items, page=page, page_size=page_size,
                total_items=total, total_pages=max(1, math.ceil(total / page_size))
            ))
        except Exception as e:
            return Result.err(str(e))

    def count(self, **criteria) -> Result[int, str]:
        try:
            query = self._session.query(ProductModel)
            for key, value in criteria.items():
                query = query.filter(getattr(ProductModel, key) == value)
            return Result.ok(query.count())
        except Exception as e:
            return Result.err(str(e))
```

## Step 3: Update kernel/container.py

Change ONE line in your container:

```python
# Before (TXT file):
from infrastructure.outgoing.product_txt_repository import ProductTxtRepository
self._product_repo = ProductTxtRepository()

# After (SQLAlchemy):
from infrastructure.outgoing.product_sqlalchemy_repository import ProductSQLAlchemyRepository
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine("postgresql://user:pass@localhost/mydb")
Session = sessionmaker(bind=engine)
session = Session()
self._product_repo = ProductSQLAlchemyRepository(session)
```

## Step 4: Run Database Migrations

```bash
# Create tables (first time only)
python -c "
from infrastructure.outgoing.product_sqlalchemy_repository import Base
from sqlalchemy import create_engine
engine = create_engine('postgresql://user:pass@localhost/mydb')
Base.metadata.create_all(engine)
"
```

## Key Points

- The **use cases don't change**. They only know about the port interface.
- The **entity doesn't change**. It's still a plain dataclass.
- The **console/REST adapter doesn't change**. It calls the same use case.
- Only the **container** and the **new adapter file** change.

This is the power of clean architecture: swap infrastructure without touching business logic.
