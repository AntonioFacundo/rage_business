# Tutorial 03: Replacing Console with REST API

## Current State

Your project uses a console menu (interactive CLI) as the incoming adapter.
This tutorial shows how to add a FastAPI REST API.

## Step 1: Install FastAPI

```bash
pip install fastapi uvicorn pydantic
```

## Step 2: Create REST Adapter

Create a new file in `infrastructure/incoming/`:

```python
# infrastructure/incoming/product_rest.py

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from kernel.container import get_container
from application.commands.create_product_command import CreateProductCommand
from application.queries.list_products_query import ListProductsQuery
from application.queries.get_product_query import GetProductQuery


# Request/Response models (Pydantic)
class CreateProductRequest(BaseModel):
    name: str


class ProductResponse(BaseModel):
    id: str
    name: str


class PaginatedResponse(BaseModel):
    items: list
    page: int
    page_size: int
    total_items: int
    total_pages: int


# Routes
def create_product_routes(app: FastAPI):
    """Register product REST routes."""

    @app.post("/products", response_model=ProductResponse)
    def create_product(request: CreateProductRequest):
        container = get_container()
        command = CreateProductCommand(name=request.name)
        result = container.get_create_product_use_case().execute(command)
        if result.is_err():
            raise HTTPException(status_code=400, detail=result.unwrap_err())
        entity = result.unwrap()
        return ProductResponse(id=entity.id, name=entity.name)

    @app.get("/products", response_model=PaginatedResponse)
    def list_products(page: int = 1, page_size: int = 20, search: str = ""):
        container = get_container()
        query = ListProductsQuery(page=page, page_size=page_size, search=search)
        result = container.get_list_products_use_case().execute(query)
        if result.is_err():
            raise HTTPException(status_code=400, detail=result.unwrap_err())
        data = result.unwrap()
        if hasattr(data, 'items'):
            return PaginatedResponse(
                items=[{"id": i.id, "name": i.name} for i in data.items],
                page=data.page, page_size=data.page_size,
                total_items=data.total_items, total_pages=data.total_pages,
            )
        return PaginatedResponse(
            items=[{"id": i.id, "name": i.name} for i in data],
            page=1, page_size=len(data), total_items=len(data), total_pages=1,
        )

    @app.get("/products/{product_id}", response_model=ProductResponse)
    def get_product(product_id: str):
        container = get_container()
        query = GetProductQuery(product_id=product_id)
        result = container.get_get_product_use_case().execute(query)
        if result.is_err():
            raise HTTPException(status_code=404, detail=result.unwrap_err())
        entity = result.unwrap()
        return ProductResponse(id=entity.id, name=entity.name)
```

## Step 3: Create the FastAPI App

```python
# app.py (project root)

from fastapi import FastAPI
from infrastructure.incoming.product_rest import create_product_routes

app = FastAPI(title="My Application API")

create_product_routes(app)


@app.get("/health")
def health():
    return {"status": "ok"}
```

## Step 4: Run the API

```bash
uvicorn app:app --reload --port 8000
```

Visit `http://localhost:8000/docs` for interactive API docs (Swagger).

## Step 5: Test with curl

```bash
# Create product
curl -X POST http://localhost:8000/products \
  -H "Content-Type: application/json" \
  -d '{"name": "Widget"}'

# List products
curl http://localhost:8000/products

# Get product by ID
curl http://localhost:8000/products/abc123
```

## Key Points

- The **use cases don't change**. Same business logic.
- The **console adapter still works**. You can keep both!
- The REST adapter translates HTTP requests into commands/queries.
- Validation happens in the command (not in the REST layer).
- The REST layer only handles HTTP-specific concerns (status codes, JSON format).
