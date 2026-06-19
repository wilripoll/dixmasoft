from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models import Offer, OfferStatus, ProductRequest, ProductRequestStatus, User
from app.schemas import CounterOfferCreate, OfferCreate


def create_offer(db: Session, product_request: ProductRequest, payload: OfferCreate, supplier: User) -> Offer:
    if product_request.status in {ProductRequestStatus.ACCEPTED, ProductRequestStatus.CLOSED, ProductRequestStatus.REJECTED}:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This product request no longer accepts offers",
        )

    offer = Offer(
        product_request_id=product_request.id,
        supplier_id=supplier.id,
        **payload.model_dump(),
    )
    product_request.status = ProductRequestStatus.IN_NEGOTIATION
    db.add(offer)
    db.commit()
    db.refresh(offer)
    return offer


def get_offer_or_404(db: Session, offer_id: int) -> Offer:
    offer = db.query(Offer).filter(Offer.id == offer_id).first()
    if not offer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Offer not found")
    return offer


def ensure_offer_belongs_to_client(offer: Offer, client: User) -> None:
    if offer.product_request.client_id != client.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only decide on your own requests")


def accept_offer(db: Session, offer: Offer, client: User) -> Offer:
    ensure_offer_belongs_to_client(offer, client)

    if offer.status not in {OfferStatus.PENDING, OfferStatus.COUNTER_OFFERED}:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="This offer cannot be accepted")

    offer.status = OfferStatus.ACCEPTED
    offer.product_request.status = ProductRequestStatus.ACCEPTED

    # Once one offer is accepted, remaining pending offers are automatically rejected.
    for other_offer in offer.product_request.offers:
        if other_offer.id != offer.id and other_offer.status in {OfferStatus.PENDING, OfferStatus.COUNTER_OFFERED}:
            other_offer.status = OfferStatus.REJECTED

    db.commit()
    db.refresh(offer)
    return offer


def reject_offer(db: Session, offer: Offer, client: User) -> Offer:
    ensure_offer_belongs_to_client(offer, client)

    if offer.status == OfferStatus.ACCEPTED:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="An accepted offer cannot be rejected")

    offer.status = OfferStatus.REJECTED
    db.commit()
    db.refresh(offer)
    return offer


def counter_offer(db: Session, offer: Offer, payload: CounterOfferCreate, client: User) -> Offer:
    ensure_offer_belongs_to_client(offer, client)

    if offer.status not in {OfferStatus.PENDING, OfferStatus.COUNTER_OFFERED}:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="This offer cannot receive a counteroffer")

    offer.status = OfferStatus.COUNTER_OFFERED
    offer.client_counter_price = payload.counter_price
    offer.client_counter_message = payload.message
    offer.product_request.status = ProductRequestStatus.IN_NEGOTIATION

    db.commit()
    db.refresh(offer)
    return offer
