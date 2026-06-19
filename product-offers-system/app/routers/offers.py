from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user, require_roles
from app.models import Offer, User, UserRole
from app.schemas import CounterOfferCreate, OfferCreate, OfferOut
from app.services.offer_service import accept_offer, counter_offer, create_offer, get_offer_or_404, reject_offer
from app.services.product_request_service import get_product_request_or_404

router = APIRouter(tags=["Offers and Decisions"])


@router.post("/product-requests/{request_id}/offers", response_model=OfferOut, status_code=status.HTTP_201_CREATED)
def create_supplier_offer(
    request_id: int,
    payload: OfferCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.SUPPLIER)),
):
    product_request = get_product_request_or_404(db, request_id)
    return create_offer(db, product_request, payload, current_user)


@router.get("/product-requests/{request_id}/offers", response_model=list[OfferOut])
def list_request_offers(
    request_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    product_request = get_product_request_or_404(db, request_id)

    if current_user.role == UserRole.CLIENT and product_request.client_id != current_user.id:
        raise HTTPException(status_code=403, detail="You can only view offers for your own requests")

    query = db.query(Offer).filter(Offer.product_request_id == request_id)
    if current_user.role == UserRole.SUPPLIER:
        query = query.filter(Offer.supplier_id == current_user.id)

    return query.order_by(Offer.created_at.desc()).all()


@router.post("/offers/{offer_id}/accept", response_model=OfferOut)
def accept_supplier_offer(
    offer_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.CLIENT)),
):
    offer = get_offer_or_404(db, offer_id)
    return accept_offer(db, offer, current_user)


@router.post("/offers/{offer_id}/reject", response_model=OfferOut)
def reject_supplier_offer(
    offer_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.CLIENT)),
):
    offer = get_offer_or_404(db, offer_id)
    return reject_offer(db, offer, current_user)


@router.post("/offers/{offer_id}/counter-offer", response_model=OfferOut)
def create_counter_offer(
    offer_id: int,
    payload: CounterOfferCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.CLIENT)),
):
    offer = get_offer_or_404(db, offer_id)
    return counter_offer(db, offer, payload, current_user)
