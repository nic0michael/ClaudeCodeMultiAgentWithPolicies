from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.crud.product import (
    create_product,
    delete_product,
    get_product,
    get_products,
    update_product,
)
from app.db.session import get_db
from app.schemas.product import ProductCreate, ProductResponse, ProductUpdate

router = APIRouter(tags=["Products"])


@router.get("/products", response_model=list[ProductResponse])
def list_products(
    category_id: int | None = Query(None, description="Filter by category ID"),
    db: Session = Depends(get_db),
):
    return get_products(db, category_id=category_id)


@router.get("/products/{id}", response_model=ProductResponse)
def read_product(id: int, db: Session = Depends(get_db)):
    product = get_product(db, id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.post("/products", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def create_new_product(body: ProductCreate, db: Session = Depends(get_db)):
    try:
        return create_product(db, body)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/products/{id}", response_model=ProductResponse)
def update_existing_product(id: int, body: ProductUpdate, db: Session = Depends(get_db)):
    try:
        product = update_product(db, id, body)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.delete("/products/{id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_product(id: int, db: Session = Depends(get_db)):
    deleted = delete_product(db, id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Product not found")
    return None
