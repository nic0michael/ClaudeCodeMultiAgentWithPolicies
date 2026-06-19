from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.db.base import Base
from app.db.session import engine
from app.routers import categories, checkout, inventory, products

# Create all tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Damascus Dagger Shop API",
    version="1.0.0",
    description="REST API for the Damascus Dagger Shop e-commerce platform.",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Override default 422 validation error to return 400
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = exc.errors()
    if errors:
        first_error = errors[0]
        msg = first_error.get("msg", "Validation error")
    else:
        msg = "Validation error"
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"detail": msg},
    )


# Handle ValueError raised by CRUD layer (e.g., invalid category_id)
@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"detail": str(exc)},
    )


# Include routers
app.include_router(products.router)
app.include_router(categories.router)
app.include_router(inventory.router)
app.include_router(checkout.router)
