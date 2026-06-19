# Python Coding Standards

Enterprise Python standards: PEP 8 style, PEP 20 philosophy, production-grade patterns.

---

## 1. Core Philosophy: PEP 20

**Enforced Principles:**
- **Explicit > implicit** — No magic
- **Simple > complex** — Solve simply first
- **Flat > nested** — Avoid deep nesting
- **Readability counts** — Code is read 10x more than written
- **One obvious way** — Follow idioms

---

## 2. Type Annotations

```python
from typing import List, Dict, Optional, Union, Callable, TypeVar, Generic
from collections.abc import Sequence, Mapping

# ❌ BAD — no type hints
def process_items(items):
    result = []
    for item in items:
        if item.active:
            result.append(item.name)
    return result

# ✅ GOOD — explicit types
def process_items(items: Sequence[Item]) -> list[str]:
    result: list[str] = []
    for item in items:
        if item.active:
            result.append(item.name)
    return result
```

### Modern Type Syntax (Python 3.9+)

```python
# ✅ GOOD — use built-in generics (Python 3.9+)
def get_items() -> list[str]:
    return ["item1", "item2"]

def get_mapping() -> dict[str, int]:
    return {"count": 42}

# ✅ GOOD — union with |
def parse_value(value: str | int | None) -> str:
    if value is None:
        return "unknown"
    return str(value)

# ❌ OLD STYLE (pre-3.9) — avoid if possible
from typing import List, Dict, Optional, Union

def get_items() -> List[str]:
    return ["item1", "item2"]
```

### Complex Type Hints

```python
from typing import TypeAlias, TypeVar, Protocol
from collections.abc import Callable

# Type aliases for clarity
UserId: TypeAlias = int
UserMap: TypeAlias = dict[UserId, "User"]

# Generic type variables
T = TypeVar("T")

def first(items: Sequence[T]) -> T | None:
    return items[0] if items else None

# Protocol for structural subtyping (duck typing with types)
class Serializable(Protocol):
    def to_json(self) -> str: ...

def save(obj: Serializable) -> None:
    data = obj.to_json()
    # save logic
```

### Enforce with mypy

```bash
# mypy.ini or pyproject.toml
[mypy]
python_version = 3.11
strict = True
warn_return_any = True
warn_unused_configs = True
disallow_untyped_defs = True
disallow_any_generics = True
```

**Rules:**
- Type hint **all** public functions and methods
- Use `typing.Any` only with documented justification
- Run `mypy --strict` in CI/CD
- Never use `# type: ignore` without a comment explaining why

---

## 3. Naming Conventions (PEP 8)

```python
# Modules: lowercase_with_underscores
# user_service.py, order_processor.py

# Classes: PascalCase
class UserService:
    pass

class OrderProcessor:
    pass

# Functions and variables: snake_case
def calculate_total(items: list[Item]) -> float:
    total_price = 0.0
    for item in items:
        total_price += item.price
    return total_price

# Constants: UPPER_SNAKE_CASE
MAX_RETRIES = 3
DEFAULT_TIMEOUT = 30.0
API_BASE_URL = "https://api.example.com"

# Private: _leading_underscore
class User:
    def __init__(self, name: str):
        self._password_hash = ""  # Private attribute
    
    def _validate(self) -> bool:  # Private method
        return len(self._password_hash) > 0

# Name mangling: __double_leading_underscore (avoid unless necessary)
class Base:
    def __init__(self):
        self.__private = "truly private"  # Name mangled to _Base__private
```

**Rules:**
- Never use single-character names except loop counters (`i`, `j`, `k`)
- Avoid abbreviations: `user_count` not `usr_cnt`
- Boolean names: `is_active`, `has_permission`, `can_edit`
- Exception classes end with `Error`: `ValidationError`, `NotFoundError`

---

## 4. Code Organization and Project Structure

### Recommended Structure (src layout)

```
my_project/
├── src/
│   └── my_package/
│       ├── __init__.py
│       ├── models/
│       │   ├── __init__.py
│       │   └── user.py
│       ├── services/
│       │   ├── __init__.py
│       │   └── user_service.py
│       ├── api/
│       │   ├── __init__.py
│       │   └── routes.py
│       └── utils/
│           ├── __init__.py
│           └── validators.py
├── tests/
│   ├── __init__.py
│   ├── test_models/
│   └── test_services/
├── pyproject.toml
├── README.md
└── .gitignore
```

### Module Organization

```python
"""Module docstring explaining purpose and usage.

Example:
    from my_package.services import UserService
    
    service = UserService()
    user = service.get_by_id(123)
"""

# 1. Standard library imports
import os
import sys
from pathlib import Path
from typing import Optional

# 2. Third-party imports
import httpx
from pydantic import BaseModel

# 3. Local imports
from my_package.models import User
from my_package.utils import validate_email
```

**Rules:**
- One import per line: `import os; import sys` ❌
- Absolute imports preferred: `from my_package.models import User` ✅
- Relative imports for sibling modules: `from .models import User` (acceptable)
- No wildcard imports: `from module import *` ❌

---

## 5. Functions and Methods

### Keep Functions Small and Focused

```python
# ❌ BAD — doing too much
def process_order(order_data: dict) -> dict:
    # validate
    if not order_data.get("items"):
        raise ValueError("No items")
    # calculate totals
    total = sum(item["price"] * item["qty"] for item in order_data["items"])
    # apply discount
    if order_data.get("coupon"):
        total *= 0.9
    # save to database
    db.save(order_data)
    # send email
    send_confirmation(order_data["email"])
    return {"total": total}

# ✅ GOOD — single responsibility per function
def process_order(order_data: dict) -> Order:
    validate_order(order_data)
    order = create_order(order_data)
    save_order(order)
    send_confirmation_email(order)
    return order

def validate_order(order_data: dict) -> None:
    if not order_data.get("items"):
        raise ValidationError("Order must contain items")

def create_order(order_data: dict) -> Order:
    total = calculate_total(order_data["items"])
    discount = apply_discount(total, order_data.get("coupon"))
    return Order(items=order_data["items"], total=discount)
```

### Function Parameters

```python
# ✅ GOOD — explicit parameters with defaults
def create_user(
    name: str,
    email: str,
    *,  # Force keyword-only arguments after this
    age: int | None = None,
    is_active: bool = True,
    roles: list[str] | None = None,
) -> User:
    if roles is None:
        roles = []
    return User(name=name, email=email, age=age, is_active=is_active, roles=roles)

# Usage
user = create_user(
    "Alice",
    "alice@example.com",
    age=30,
    roles=["admin"]
)
```

**Rules:**
- **Maximum 5 parameters** — If more, use a dataclass or Pydantic model
- **Use keyword-only arguments** (after `*`) for clarity
- **Never use mutable defaults** — `def func(items=[])` ❌
- **Always provide type hints** for parameters and return values

---

## 6. Classes and Object-Oriented Design

### Use Dataclasses for Data Containers

```python
from dataclasses import dataclass, field
from datetime import datetime

# ✅ GOOD — dataclass for structured data
@dataclass(frozen=True)  # Immutable
class User:
    id: int
    name: str
    email: str
    created_at: datetime = field(default_factory=datetime.now)
    roles: list[str] = field(default_factory=list)
    
    def is_admin(self) -> bool:
        return "admin" in self.roles

# ❌ BAD — manual __init__ for simple data
class User:
    def __init__(self, id: int, name: str, email: str):
        self.id = id
        self.name = name
        self.email = email
```

### Pydantic for Validation

```python
from pydantic import BaseModel, EmailStr, Field, validator

class UserCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    age: int = Field(..., ge=18, le=120)
    
    @validator("name")
    def name_must_not_contain_numbers(cls, v: str) -> str:
        if any(char.isdigit() for char in v):
            raise ValueError("Name cannot contain numbers")
        return v

# Usage
try:
    user = UserCreate(name="Alice", email="alice@example.com", age=25)
except ValidationError as e:
    print(e.json())
```

### Class Design Principles

```python
# ✅ GOOD — composition over inheritance
class OrderService:
    def __init__(
        self,
        repository: OrderRepository,
        payment_gateway: PaymentGateway,
        notifier: EmailNotifier,
    ):
        self._repository = repository
        self._payment_gateway = payment_gateway
        self._notifier = notifier
    
    def process_order(self, order: Order) -> None:
        self._payment_gateway.charge(order.total)
        self._repository.save(order)
        self._notifier.send_confirmation(order.user_email)

# ❌ BAD — deep inheritance hierarchy
class Service:
    pass

class OrderService(Service):
    pass

class PremiumOrderService(OrderService):
    pass
```

**Rules:**
- **Composition over inheritance** — Favor dependency injection
- **SOLID principles** apply to Python too
- **Use dataclasses** for data, regular classes for behavior
- **Private attributes** start with `_`
- **Property decorators** for computed attributes

```python
class User:
    def __init__(self, first_name: str, last_name: str):
        self._first_name = first_name
        self._last_name = last_name
    
    @property
    def full_name(self) -> str:
        return f"{self._first_name} {self._last_name}"
```

---

## 7. Error Handling

### Custom Exceptions

```python
# ✅ GOOD — specific exception hierarchy
class ApplicationError(Exception):
    """Base exception for application errors."""

class ValidationError(ApplicationError):
    """Raised when validation fails."""

class NotFoundError(ApplicationError):
    """Raised when a resource is not found."""

class AuthenticationError(ApplicationError):
    """Raised when authentication fails."""

# Usage
def get_user(user_id: int) -> User:
    user = repository.find_by_id(user_id)
    if user is None:
        raise NotFoundError(f"User {user_id} not found")
    return user
```

### Exception Handling Rules

```python
# ✅ GOOD — specific exceptions
try:
    user = get_user(user_id)
    process_user(user)
except NotFoundError as e:
    logger.warning("User not found: %s", e)
    return None
except ValidationError as e:
    logger.error("Validation failed: %s", e)
    raise

# ❌ BAD — bare except
try:
    dangerous_operation()
except:  # Catches everything including KeyboardInterrupt!
    pass

# ❌ BAD — swallowing exceptions
try:
    process_data()
except Exception:
    pass  # Silent failure — never do this

# ✅ GOOD — re-raise or log
try:
    process_data()
except Exception as e:
    logger.exception("Failed to process data")
    raise ProcessingError("Data processing failed") from e
```

**Rules:**
- **Never use bare `except:`** — catches system exits
- **Catch specific exceptions** — avoid catching `Exception` unless necessary
- **Never swallow exceptions** — always log or re-raise
- **Use `raise ... from ...`** to preserve exception context
- **Custom exceptions** derive from `ApplicationError` or `Exception`

---

## 8. Context Managers

### Use Context Managers for Resources

```python
from contextlib import contextmanager
from typing import Generator

# ✅ GOOD — built-in context managers
with open("file.txt") as f:
    content = f.read()

# Database connection
with get_db_connection() as conn:
    conn.execute("SELECT * FROM users")

# ✅ GOOD — custom context manager (class-based)
class DatabaseConnection:
    def __enter__(self):
        self.conn = connect_to_db()
        return self.conn
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.conn.close()
        return False  # Don't suppress exceptions

# ✅ GOOD — custom context manager (function-based)
@contextmanager
def temporary_file(filename: str) -> Generator[Path, None, None]:
    path = Path(filename)
    try:
        path.touch()
        yield path
    finally:
        if path.exists():
            path.unlink()

# Usage
with temporary_file("temp.txt") as f:
    f.write_text("Hello")
```

---

## 9. Comprehensions and Generators

### List/Dict/Set Comprehensions

```python
# ✅ GOOD — readable comprehensions
numbers = [1, 2, 3, 4, 5]
squares = [n ** 2 for n in numbers]
evens = [n for n in numbers if n % 2 == 0]

# Dictionary comprehension
user_map = {user.id: user.name for user in users}

# Set comprehension
unique_names = {user.name for user in users}

# ❌ BAD — complex comprehension (use regular loop)
result = [
    process(item, ctx)
    for sublist in nested_list
    for item in sublist
    if validate(item) and item.active and item.score > threshold
]

# ✅ GOOD — break down complex logic
result = []
for sublist in nested_list:
    for item in sublist:
        if validate(item) and item.active and item.score > threshold:
            result.append(process(item, ctx))
```

### Generator Expressions (Memory Efficient)

```python
# ✅ GOOD — generator for large datasets
total = sum(item.price for item in large_item_list)

# ❌ BAD — loads entire list into memory
total = sum([item.price for item in large_item_list])

# ✅ GOOD — generator function
def read_large_file(path: str) -> Generator[str, None, None]:
    with open(path) as f:
        for line in f:
            yield line.strip()

# Usage
for line in read_large_file("huge.txt"):
    process(line)
```

---

## 10. Async/Await Patterns

### Async Functions

```python
import asyncio
import httpx
from typing import AsyncIterator

# ✅ GOOD — async function with proper typing
async def fetch_user(user_id: int) -> User:
    async with httpx.AsyncClient() as client:
        response = await client.get(f"/api/users/{user_id}")
        response.raise_for_status()
        return User(**response.json())

# ✅ GOOD — gather multiple async operations
async def fetch_multiple_users(user_ids: list[int]) -> list[User]:
    tasks = [fetch_user(user_id) for user_id in user_ids]
    return await asyncio.gather(*tasks)

# ✅ GOOD — async generator
async def fetch_paginated_users() -> AsyncIterator[User]:
    page = 1
    while True:
        users = await fetch_users_page(page)
        if not users:
            break
        for user in users:
            yield user
        page += 1

# Usage
async for user in fetch_paginated_users():
    process_user(user)
```

### Async Rules

- **Use `async`/`await` for I/O-bound operations** (API calls, database, file I/O)
- **Never block the event loop** — no `time.sleep()`, use `asyncio.sleep()`
- **Use `asyncio.gather()` for concurrent operations**
- **Async context managers** — `async with`
- **Don't mix sync and async** without explicit bridges (`asyncio.to_thread`)

---

## 11. Testing with pytest

### Test Structure

```python
import pytest
from my_package.services import UserService
from my_package.models import User

# ✅ GOOD — clear test function names
def test_create_user_with_valid_data_returns_user():
    # Arrange
    service = UserService()
    name = "Alice"
    email = "alice@example.com"
    
    # Act
    user = service.create_user(name, email)
    
    # Assert
    assert user.name == name
    assert user.email == email
    assert user.id is not None

# ✅ GOOD — parameterized tests
@pytest.mark.parametrize(
    "email,expected",
    [
        ("valid@example.com", True),
        ("invalid", False),
        ("@example.com", False),
        ("user@", False),
    ],
)
def test_email_validation(email: str, expected: bool):
    assert is_valid_email(email) == expected

# ✅ GOOD — fixtures for setup
@pytest.fixture
def db_session():
    session = create_test_session()
    yield session
    session.rollback()
    session.close()

def test_save_user_persists_to_database(db_session):
    user = User(name="Alice", email="alice@example.com")
    db_session.add(user)
    db_session.commit()
    
    retrieved = db_session.query(User).filter_by(email="alice@example.com").first()
    assert retrieved is not None
    assert retrieved.name == "Alice"
```

### Testing Rules

1. **Test naming**: `test_<what>_<condition>_<expected>`
2. **AAA pattern**: Arrange, Act, Assert
3. **One assertion focus** per test
4. **Use fixtures** for setup/teardown
5. **Parametrize** data-driven tests
6. **Mock only at system boundaries** (external APIs, databases)
7. **Never test implementation details** — test behavior

---

## 12. Modern Python Features

### F-Strings (Python 3.6+)

```python
name = "Alice"
age = 30

# ✅ GOOD — f-strings
message = f"User {name} is {age} years old"
formatted = f"Total: ${price:.2f}"

# ❌ OLD — avoid
message = "User {} is {} years old".format(name, age)
message = "User %s is %s years old" % (name, age)
```

### Walrus Operator `:=` (Python 3.8+)

```python
# ✅ GOOD — avoid duplicate calls
if (user := get_user(user_id)) is not None:
    process_user(user)

# ✅ GOOD — in comprehensions
filtered = [result for item in items if (result := process(item)) is not None]
```

### Pattern Matching (Python 3.10+)

```python
def handle_response(response):
    match response.status:
        case 200:
            return response.json()
        case 404:
            raise NotFoundError()
        case 500 | 502 | 503:
            raise ServerError()
        case _:
            raise UnexpectedError()
```

### Pathlib Over os.path

```python
from pathlib import Path

# ✅ GOOD — pathlib
config_path = Path("config") / "settings.json"
if config_path.exists():
    content = config_path.read_text()

# ❌ OLD — os.path
import os
config_path = os.path.join("config", "settings.json")
if os.path.exists(config_path):
    with open(config_path) as f:
        content = f.read()
```

---

## 13. Code Quality Tools

### Essential Tools

```toml
# pyproject.toml
[tool.ruff]
line-length = 100
target-version = "py311"

[tool.ruff.lint]
select = [
    "E",   # pycodestyle errors
    "W",   # pycodestyle warnings
    "F",   # pyflakes
    "I",   # isort
    "B",   # flake8-bugbear
    "C4",  # flake8-comprehensions
    "UP",  # pyupgrade
]

[tool.mypy]
python_version = "3.11"
strict = true
warn_return_any = true

[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = ["test_*.py"]
python_functions = ["test_*"]
```

### Pre-commit Hooks

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.3.0
    hooks:
      - id: ruff
        args: [--fix]
      - id: ruff-format

  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.9.0
    hooks:
      - id: mypy
        additional_dependencies: [types-requests]
```

---

## 14. Best Practices Summary

1. **Type hints everywhere** — Enforce with `mypy --strict`
2. **PEP 8 naming** — snake_case, PascalCase, UPPER_CASE
3. **Dataclasses for data** — Pydantic for validation
4. **Small focused functions** — Max 20 lines, single responsibility
5. **Explicit exception handling** — Never bare `except`
6. **Context managers** — For all resource management
7. **Comprehensions** — For simple transformations only
8. **Async for I/O** — Never block the event loop
9. **Pytest for tests** — AAA pattern, fixtures, parametrize
10. **Code quality tools** — ruff, mypy, pre-commit hooks
11. **F-strings** — Modern string formatting
12. **Pathlib** — Over os.path
13. **No mutable defaults** — Use `None` with default factory
14. **Document with docstrings** — Google or NumPy style
15. **Virtual environments** — Always use venv or poetry
