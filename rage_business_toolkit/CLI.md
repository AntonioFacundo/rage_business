# Rage Business CLI Reference

Entry point: `rage_business_toolkit/rage.py`

## Global Options

- **`--root`, `-r`** - Project root directory. Default: cwd, or first parent containing `domain/` or `application/`.
- **`--force`, `-f`** - Overwrite existing files.

## Commands

### project:init [name]

Creates the full project layout with all directories, `main.py`, `pyproject.toml`, `.gitignore`, etc.

```bash
python rage.py project:init my_service
```

### feature:new \<name\>

**The most important command.** Generates a complete feature with all layers:

```bash
python rage.py feature:new product
```

Generates:
- `domain/entities/product.py` - Entity
- `domain/events/product_created.py` - Event
- `application/ports/product_repository_port.py` - Port
- `application/commands/create_product_command.py` - Command with validation
- `application/queries/list_products_query.py` - List query
- `application/queries/get_product_query.py` - Get by ID query
- `application/use_cases/create_product.py` - Create use case
- `application/use_cases/list_products.py` - List use case
- `application/use_cases/get_product.py` - Get use case
- `infrastructure/outgoing/product_txt_repository.py` - TXT file adapter
- `infrastructure/incoming/product_console.py` - Console menu
- `tests/unit/test_product.py` - Unit tests
- Updates `kernel/container.py` and `main.py` automatically

### entity:new \<name\>

```bash
python rage.py entity:new user
# -> domain/entities/user.py, class User
```

### value_object:new \<name\>

```bash
python rage.py value_object:new email
# -> domain/value_objects/email.py, class Email
```

### event:new \<name\>

```bash
python rage.py event:new user_created
# -> domain/events/user_created.py, class UserCreated(EventBase)
```

### command:new \<name\>

```bash
python rage.py command:new create_user
# -> application/commands/create_user_command.py, class CreateUserCommand(CommandBase)
```

### query:new \<name\>

```bash
python rage.py query:new list_users
# -> application/queries/list_users_query.py, class ListUsersQuery(QueryBase)
```

### use_case:new \<name\>

```bash
python rage.py use_case:new create_user
# -> application/use_cases/create_user.py, class CreateUserUseCase(UseCaseBase)
```

### port:new \<name\>

```bash
python rage.py port:new payment_gateway
# -> application/ports/payment_gateway_port.py, class PaymentGatewayPort(Protocol)
```

### adapter:new \<name\> [--type TYPE]

```bash
python rage.py adapter:new user                    # TXT file repository
python rage.py adapter:new redis_cache --type cache # In-memory cache
python rage.py adapter:new stripe --type http       # Mock HTTP client
python rage.py adapter:new orders --type queue      # In-memory queue
python rage.py adapter:new cleanup --type scheduler # Mock scheduler
```

### incoming:new \<name\> [--type TYPE]

```bash
python rage.py incoming:new product --type console    # Console menu
python rage.py incoming:new product --type rest        # FastAPI stub
python rage.py incoming:new notifications --type websocket  # WebSocket stub
python rage.py incoming:new cleanup --type cron        # Cron stub
```

### list:entities

```bash
python rage.py list:entities
# Domain entities (3):
#   - product (Product)
#   - order (Order)
#   - user (User)
```

### list:use_cases

```bash
python rage.py list:use_cases
```

### list:ports

```bash
python rage.py list:ports
```

### list:adapters

```bash
python rage.py list:adapters
```

### doctor

Check project health:

```bash
python rage.py doctor
# Rage Doctor - Project Health Check
# ==================================================
#   Checks passed: 15
#   Issues found: 2
#   [!] PORT without adapter: payment_gateway_port
#   [!] USE CASE without test: process_payment
```

## Finding the Project Root

For all commands except `project:init`, the CLI infers the project root:

1. Start from cwd
2. Walk up to first directory containing `domain/` or `application/`
3. If none found, use cwd

## Exit Codes

- **0** - Success
- **1** - Error
