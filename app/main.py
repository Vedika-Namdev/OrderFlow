from fastapi import FastAPI, Request
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from app.database import engine, Base
from app import models
from app.routers import auth as auth_router
from app.routers import products as products_router
from app.routers import orders as orders_router

Base.metadata.create_all(bind=engine)

# Rate Limiter setup (IP address ke basis par requests limit karega)
limiter = Limiter(key_func=get_remote_address)

app = FastAPI(
    title="OrderFlow API",
    description="Inventory & Order Management System built with FastAPI, SQLAlchemy, JWT & Rate Limiting",
    version="1.0.0"
)

# Rate limiter ko app ke saath attach karna
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Routers include karna
app.include_router(auth_router.router)
app.include_router(products_router.router)
app.include_router(orders_router.router)


@app.get("/")
@limiter.limit("10/minute")
def read_root(request: Request):
    return {
        "message": "Welcome to OrderFlow API!",
        "status": "running",
        "docs": "/docs"
    }