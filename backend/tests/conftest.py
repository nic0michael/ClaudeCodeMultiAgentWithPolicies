import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.db.session import get_db
from app.main import app


@pytest.fixture(scope="session")
def engine():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    yield engine
    engine.dispose()


@pytest.fixture(scope="function")
def db(engine):
    connection = engine.connect()
    transaction = connection.begin()
    session_factory = sessionmaker(bind=connection)
    session = session_factory()
    yield session
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture(scope="function")
def client(db):
    def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


# --- Helper fixtures ---

@pytest.fixture
def sample_category(client):
    """Create and return a sample category."""
    response = client.post("/categories", json={"name": "Test Category", "description": "A test category"})
    assert response.status_code == 201
    return response.json()


@pytest.fixture
def sample_product(client, sample_category):
    """Create and return a sample product (depends on sample_category)."""
    data = {
        "name": "Test Product",
        "description": "A test product description",
        "price": 299.99,
        "material": "Damascus Steel",
        "image_url": "assets/images/products/test.jpg",
        "category_id": sample_category["id"],
    }
    response = client.post("/products", json=data)
    assert response.status_code == 201
    return response.json()


@pytest.fixture
def sample_product_with_inventory(client, sample_product, db):
    """Create a product with inventory record."""
    from app.models.inventory import Inventory
    from datetime import datetime, timezone

    inv = Inventory(
        product_id=sample_product["id"],
        quantity_available=25,
        last_updated=datetime.now(timezone.utc),
    )
    db.add(inv)
    db.commit()
    return sample_product
