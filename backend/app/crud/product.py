from sqlalchemy.orm import Session

from app.models.category import Category
from app.models.product import Product
from app.schemas.product import ProductCreate, ProductUpdate


def get_product(db: Session, product_id: int) -> Product | None:
    return db.query(Product).filter(Product.id == product_id).first()


def get_products(db: Session, category_id: int | None = None) -> list[Product]:
    query = db.query(Product)
    if category_id is not None:
        # Only return products whose category actually exists
        query = query.join(Category).filter(Product.category_id == category_id)
    return query.all()


def create_product(db: Session, schema: ProductCreate) -> Product:
    # Verify category exists
    category = db.query(Category).filter(Category.id == schema.category_id).first()
    if category is None:
        raise ValueError(f"Category with id {schema.category_id} does not exist")
    product = Product(**schema.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


def update_product(db: Session, product_id: int, schema: ProductUpdate) -> Product | None:
    product = get_product(db, product_id)
    if product is None:
        return None
    update_data = schema.model_dump(exclude_unset=True)
    if "category_id" in update_data and update_data["category_id"] is not None:
        category = db.query(Category).filter(Category.id == update_data["category_id"]).first()
        if category is None:
            raise ValueError(f"Category with id {update_data['category_id']} does not exist")
    for key, value in update_data.items():
        setattr(product, key, value)
    db.commit()
    db.refresh(product)
    return product


def delete_product(db: Session, product_id: int) -> bool:
    product = get_product(db, product_id)
    if product is None:
        return False
    # Delete associated inventory first
    if product.inventory:
        db.delete(product.inventory)
    db.delete(product)
    db.commit()
    return True
