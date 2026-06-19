from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models import ProductRequest, User
from app.schemas import ProductRequestCreate


def create_product_request(db: Session, payload: ProductRequestCreate, client: User) -> ProductRequest:
    product_request = ProductRequest(client_id=client.id, **payload.model_dump())
    db.add(product_request)
    db.commit()
    db.refresh(product_request)
    return product_request


def get_product_request_or_404(db: Session, request_id: int) -> ProductRequest:
    product_request = db.query(ProductRequest).filter(ProductRequest.id == request_id).first()
    if not product_request:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product request not found")
    return product_request
