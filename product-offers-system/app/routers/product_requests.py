from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user, require_roles
from app.models import ProductRequest, User, UserRole
from app.schemas import ProductRequestCreate, ProductRequestOut
from app.services.product_request_service import create_product_request, get_product_request_or_404

router = APIRouter(prefix="/product-requests", tags=["Product Requests"])


@router.post("", response_model=ProductRequestOut, status_code=status.HTTP_201_CREATED)
def create_request(
    payload: ProductRequestCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.CLIENT)),
):
    return create_product_request(db, payload, current_user)


@router.get("", response_model=list[ProductRequestOut])
def list_requests(
    status_filter: str | None = Query(default=None, alias="status"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(ProductRequest)

    if current_user.role == UserRole.CLIENT:
        query = query.filter(ProductRequest.client_id == current_user.id)

    if status_filter:
        query = query.filter(ProductRequest.status == status_filter)

    return query.order_by(ProductRequest.created_at.desc()).all()


@router.get("/{request_id}", response_model=ProductRequestOut)
def get_request(
    request_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    product_request = get_product_request_or_404(db, request_id)
    if current_user.role == UserRole.CLIENT and product_request.client_id != current_user.id:
        raise HTTPException(status_code=403, detail="You can only view your own requests")
    return product_request
