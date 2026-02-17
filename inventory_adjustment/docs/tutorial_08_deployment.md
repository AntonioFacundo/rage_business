# Tutorial 08: Deployment

## Overview

Once you've replaced mocks with real implementations, you're ready to deploy.

## Option A: Docker

### Dockerfile

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY pyproject.toml .
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# For FastAPI
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
```

### docker-compose.yml

```yaml
version: "3.9"

services:
  app:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/mydb
      - REDIS_URL=redis://redis:6379/0
    depends_on:
      - db
      - redis

  db:
    image: postgres:16
    environment:
      POSTGRES_USER: user
      POSTGRES_PASSWORD: pass
      POSTGRES_DB: mydb
    volumes:
      - pgdata:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine

volumes:
  pgdata:
```

### Run

```bash
docker-compose up -d
```

## Option B: AWS (Lambda + API Gateway)

For serverless deployment, wrap use cases in Lambda handlers:

```python
# lambda_handler.py

import json
from kernel.container import get_container, Container
from application.commands.create_product_command import CreateProductCommand

# Initialize container once (Lambda cold start)
container = Container(...)


def create_product_handler(event, context):
    body = json.loads(event["body"])
    command = CreateProductCommand(name=body["name"])
    result = container.get_create_product_use_case().execute(command)

    if result.is_ok():
        entity = result.unwrap()
        return {
            "statusCode": 200,
            "body": json.dumps({"id": entity.id, "name": entity.name}),
        }
    else:
        return {
            "statusCode": 400,
            "body": json.dumps({"error": result.unwrap_err()}),
        }
```

## Option C: Traditional Server

```bash
# Install production dependencies
pip install gunicorn

# Run with Gunicorn (production WSGI server)
gunicorn app:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

## Environment Configuration

Use environment variables for configuration:

```python
# kernel/container.py
import os

class Container:
    def __init__(self):
        db_url = os.getenv("DATABASE_URL", "sqlite:///local.db")
        redis_url = os.getenv("REDIS_URL", None)

        # Use real DB if DATABASE_URL is set, otherwise TXT files
        if "postgresql" in db_url or "mysql" in db_url:
            from infrastructure.outgoing.product_sqlalchemy_repository import ProductSQLAlchemyRepository
            self._product_repo = ProductSQLAlchemyRepository(db_url)
        else:
            from infrastructure.outgoing.product_txt_repository import ProductTxtRepository
            self._product_repo = ProductTxtRepository()
```

## Deployment Checklist

- [ ] Replace TXT file repositories with real database adapters
- [ ] Replace console incoming adapter with REST API
- [ ] Add environment variables for configuration
- [ ] Add health check endpoint (`GET /health`)
- [ ] Add logging (replace print statements)
- [ ] Add error handling middleware
- [ ] Run all tests (unit + integration)
- [ ] Set up CI/CD pipeline
- [ ] Configure monitoring/alerting

## Key Points

- The architecture supports ANY deployment model (Docker, Lambda, bare metal)
- The container decides which adapters to use based on environment
- Business logic is EXACTLY the same across all deployment options
- Start with TXT + console, deploy with PostgreSQL + FastAPI + Docker
