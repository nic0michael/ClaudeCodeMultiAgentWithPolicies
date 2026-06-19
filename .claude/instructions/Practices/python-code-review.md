# Python Code Review Standards

**Prerequisites:** Read [code-review-practices.md](./code-review-practices.md) for universal principles.

---

## 1. Naming Conventions (PEP 8)

```python
class UserService:        # PascalCase for classes
def calculate_total():    # snake_case for functions
user_count = 0            # snake_case for variables
MAX_RETRIES = 3           # UPPER_SNAKE_CASE for constants
_private_method()         # Leading underscore for private
__name_mangled()          # Double underscore for name mangling (rare)
```

---

## 2. Type Annotations

**Always Use Type Hints:**
```python
# ❌ def process_items(items): ...
# ✅ def process_items(items: Sequence[Item]) -> list[str]: ...
```

**Modern Syntax (Python 3.9+):**
```python
# ✅ Use built-in generics
def get_users() -> list[User]: ...
def get_counts() -> dict[str, int]: ...
def parse_value(value: str | int | None) -> str: ...  # Union with |

# ❌ OLD: from typing import List, Dict, Optional, Union
```

**Review Rule:** All public functions must have type hints. Run `mypy --strict` in CI/CD.

---

## 3. Function Design

**Max 20 Lines, Max 5 Parameters:**
```python
# ✅ Extract focused functions
def process_order(order_data: dict) -> Order:
    validate_order(order_data)
    order = create_order(order_data)
    save_order(order)
    send_confirmation_email(order)
    return order

# ✅ Use dataclass for many parameters
@dataclass
class UserCreateRequest:
    name: str
    email: str
    age: int
    # ... more fields

def create_user(request: UserCreateRequest) -> User: ...
```

**Keyword-Only Arguments:**
```python
# ✅ Force keyword arguments
def create_user(
    name: str,
    email: str,
    *,  # Everything after must be keyword-only
    age: int | None = None,
    is_active: bool = True,
) -> User: ...

# Must call: create_user("Alice", "alice@example.com", age=30, is_active=True)
```

---

## 4. Exception Handling

**Never Use Bare except:**
```python
# 🔴 CRITICAL: try: ... except: pass  # Catches SystemExit, KeyboardInterrupt!
# ✅ try: ... except ProcessingError as e: logger.exception(...); raise
```

**Use Exception Context:**
```python
# ❌ except RequestException: raise ProcessingError("API failed")  # Loses context
# ✅ except RequestException as e: raise ProcessingError("API failed") from e
```

---

## 5. Dataclasses and Pydantic

**Dataclasses for Data Containers:**
```python
from dataclasses import dataclass, field

@dataclass(frozen=True)  # Immutable
class User:
    id: int
    name: str
    email: str
    created_at: datetime = field(default_factory=datetime.now)
    roles: list[str] = field(default_factory=list)
```

**Pydantic for Validation:**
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
```

**Review Rule:** Use `@dataclass` for internal data, `Pydantic` for API validation.

---

## 6. Mutable Default Arguments

**Never Use Mutable Defaults:**
```python
# 🔴 CRITICAL: def add_item(item: str, items: list = []): ...  # All calls share same list!
# ✅ def add_item(item: str, items: list[str] | None = None):
#     if items is None: items = []
# ✅ @dataclass
#    class Container:
#        items: list[str] = field(default_factory=list)
```

**Review Rule:** Flag any `def func(items=[])` as 🔴 CRITICAL.

---

## 7. Context Managers

**Always Use Context Managers for Resources:**
```python
# ❌ file = open("data.txt"); content = file.read(); file.close()
# ✅ with open("data.txt") as file: content = file.read()

# Custom context manager
from contextlib import contextmanager

@contextmanager
def temporary_file(filename: str) -> Generator[Path, None, None]:
    path = Path(filename)
    try:
        path.touch()
        yield path
    finally:
        if path.exists(): path.unlink()
```

**Review Rule:** File ops, DB connections, locks must use context managers.

---

## 8. List Comprehensions vs Loops

**Use Comprehensions for Simple Transformations:**
```python
# ✅ squares = [n ** 2 for n in numbers]
# ✅ evens = [n for n in numbers if n % 2 == 0]
```

**Use Loops for Complex Logic:**
```python
# ❌ Complex comprehension with multiple clauses
# ✅ Use explicit loop for clarity
```

**Review Rule:** If comprehension has >2 clauses or is hard to read, use loop.

---

## 9. Generator Expressions (Memory Efficiency)

```python
# 🟡 WARNING: total = sum([item.price for item in large_list])  # Loads entire list
# ✅ total = sum(item.price for item in large_list)  # Generator

def read_large_file(path: str) -> Generator[str, None, None]:
    with open(path) as f:
        for line in f:
            yield line.strip()
```

**Review Rule:** For large datasets, use generators instead of list comprehensions.

---

## 10. Async/Await Patterns

**Never Block the Event Loop:**
```python
# 🔴 CRITICAL: async def fetch_user(): time.sleep(1)  # BLOCKING
# ✅ async def fetch_user(): await asyncio.sleep(1)

# 🔴 CRITICAL: async def get_user(): user = db.query(User).first()  # BLOCKS
# ✅ async def get_user():
#     async with get_db_session() as session:
#         result = await session.execute(select(User).where(User.id == user_id))
```

**Concurrent Operations:**
```python
# ✅ async def fetch_multiple_users(user_ids: list[int]) -> list[User]:
#     tasks = [fetch_user(user_id) for user_id in user_ids]
#     return await asyncio.gather(*tasks)
```

**Review Rule:** In async code, no `time.sleep()`, no sync DB calls, no blocking I/O.

---

## 11. Testing with pytest

**Test Naming:**
```python
def test_create_user_with_valid_data_returns_user():
    # Arrange
    service = UserService()
    # Act
    user = service.create_user("Alice", "alice@example.com")
    # Assert
    assert user.name == "Alice"
    assert user.id is not None
```

**Parametrized Tests:**
```python
@pytest.mark.parametrize("email,expected", [
    ("valid@example.com", True),
    ("invalid", False),
])
def test_email_validation(email: str, expected: bool):
    assert is_valid_email(email) == expected
```

**Fixtures:**
```python
@pytest.fixture
def db_session():
    session = create_test_session()
    yield session
    session.rollback()
    session.close()

def test_save_user(db_session, sample_user):
    db_session.add(sample_user)
    db_session.commit()
    assert db_session.query(User).filter_by(email=sample_user.email).first() is not None
```

**Review Rule:** Tests must follow AAA pattern, have clear names.

---

## 12. FastAPI Specific

**Endpoint Design:**
```python
from fastapi import APIRouter, Depends, HTTPException, status

router = APIRouter(prefix="/api/v1/users", tags=["users"])

@router.get("/{user_id}", response_model=UserResponse, status_code=status.HTTP_200_OK)
async def get_user(
    user_id: int,
    service: UserService = Depends(get_user_service),
) -> User:
    """Get user by ID."""
    user = await service.get_by_id(user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"User {user_id} not found")
    return user

@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(request: UserCreate, service: UserService = Depends(get_user_service)) -> User:
    """Create a new user."""
    return await service.create(request)
```

**Checklist:**
- [ ] Uses `response_model` (Pydantic) for all responses
- [ ] Uses correct `status_code` (200, 201, 204, 404)
- [ ] Uses `HTTPException` for errors
- [ ] Uses `Depends()` for dependency injection
- [ ] Has docstring
- [ ] No business logic in route (delegate to service)

---

## 13. Security Review

**SQL Injection:**
```python
# 🔴 CRITICAL: query = f"SELECT * FROM users WHERE email = '{email}'"
# ✅ query = "SELECT * FROM users WHERE email = %s"
#    cursor.execute(query, (email,))
# ✅ user = session.query(User).filter_by(email=email).first()
```

**Command Injection:**
```python
# 🔴 CRITICAL: os.system(f"cat {filename}")
# ✅ subprocess.run(["cat", filename], capture_output=True, check=True)
```

**Path Traversal:**
```python
# 🔴 CRITICAL: with open(f"uploads/{filename}") as f: ...  # User can use ../../../etc/passwd
# ✅ def safe_open(filename: str) -> Path:
#     base_dir = Path("uploads").resolve()
#     file_path = (base_dir / filename).resolve()
#     if not file_path.is_relative_to(base_dir):
#         raise ValueError("Invalid file path")
#     return file_path
```

**Hardcoded Secrets:**
```python
# 🔴 CRITICAL: API_KEY = "sk_live_abc123xyz"
# ✅ API_KEY = os.getenv("API_KEY")
# ✅ from pydantic_settings import BaseSettings
#    class Settings(BaseSettings):
#        api_key: str
#        class Config: env_file = ".env"
```

---

## 14. Performance Review

**Avoid N+1 Queries:**
```python
# 🔴 CRITICAL: users = session.query(User).all()  # 1 query
#              for user in users: print(user.orders)  # N queries
# ✅ users = session.query(User).options(joinedload(User.orders)).all()
```

**Use Built-ins:**
```python
# 🟡 WARNING: total = 0; for item in items: total += item.price
# ✅ total = sum(item.price for item in items)

# 🟡 WARNING: result = ""; for item in items: result += item + ","
# ✅ result = ",".join(items)
```

---

## 15. Review Checklist

**Python Conventions:**
- [ ] snake_case for functions and variables
- [ ] PascalCase for classes
- [ ] UPPER_SNAKE_CASE for constants
- [ ] Leading underscore for private

**Type Hints:**
- [ ] All public functions have type hints
- [ ] Modern syntax: `list[str]` not `List[str]`
- [ ] Uses `|` for unions (Python 3.10+)
- [ ] Runs `mypy --strict` without errors

**Functions:**
- [ ] Max 20 lines per function
- [ ] Max 5 parameters
- [ ] Keyword-only arguments after `*`
- [ ] No mutable default arguments

**Exception Handling:**
- [ ] Never use bare `except:`
- [ ] Never swallow exceptions
- [ ] Use `raise ... from ...` for context
- [ ] Custom exception hierarchy

**Data Structures:**
- [ ] Dataclasses for data containers
- [ ] Pydantic for validation
- [ ] Context managers for resources
- [ ] Generators for large datasets

**Async Code:**
- [ ] No `time.sleep()` in async functions
- [ ] No blocking I/O in async functions
- [ ] Uses `asyncio.gather()` for concurrency
- [ ] Proper async/await throughout

**FastAPI:**
- [ ] Uses `response_model` (Pydantic)
- [ ] Correct status codes
- [ ] `HTTPException` for errors
- [ ] `Depends()` for dependency injection

**Testing:**
- [ ] Test names: `test_<what>_<condition>_<expected>`
- [ ] AAA pattern (Arrange, Act, Assert)
- [ ] Fixtures for setup
- [ ] Parametrized tests for data-driven cases

**Security:**
- [ ] No SQL injection (use parameterized queries)
- [ ] No command injection (use subprocess with list)
- [ ] No path traversal (validate paths)
- [ ] No hardcoded secrets

---

## Priority

1. Read [code-review-practices.md](./code-review-practices.md) for universal principles
2. Prioritize: 🔴 CRITICAL > 🟡 WARNING > 🔵 SUGGESTION
3. Provide concrete Python examples
4. Run tools: `mypy --strict`, `ruff check`, `pytest` before review
