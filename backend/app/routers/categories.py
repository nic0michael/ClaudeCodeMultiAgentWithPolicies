from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.crud.category import (
    create_category,
    delete_category,
    get_categories,
    get_category,
    update_category,
)
from app.db.session import get_db
from app.schemas.category import CategoryCreate, CategoryResponse, CategoryUpdate

router = APIRouter(tags=["Categories"])


@router.get("/categories", response_model=list[CategoryResponse])
def list_categories(db: Session = Depends(get_db)):
    return get_categories(db)


@router.post("/categories", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
def create_new_category(body: CategoryCreate, db: Session = Depends(get_db)):
    return create_category(db, body)


@router.put("/categories/{id}", response_model=CategoryResponse)
def update_existing_category(id: int, body: CategoryUpdate, db: Session = Depends(get_db)):
    category = update_category(db, id, body)
    if category is None:
        raise HTTPException(status_code=404, detail="Category not found")
    return category


@router.delete("/categories/{id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_category(id: int, db: Session = Depends(get_db)):
    deleted = delete_category(db, id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Category not found")
    return None
