from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.routers import auth, offers, product_requests

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Product Requests and Supplier Offers API",
    description="Technical test API for product requests, supplier offers, and client decisions.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(product_requests.router)
app.include_router(offers.router)


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok"}
