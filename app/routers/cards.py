from datetime import date, timedelta
from random import randint
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..config import settings
from ..database import get_db
from ..models import Account, Card, CardType, AccountStatus, User, CardStatus
from ..schemas import CardCreate, CardOut
from ..dependencies import get_current_user
from ..utils.rate_limit import InMemoryRateLimiter

router = APIRouter(prefix=f"{settings.API_PREFIX}/cards", tags=["Cards"])

rate_limiter = InMemoryRateLimiter(max_requests=5, window_seconds=60)


def generate_card_number() -> str:
	# 16-digit pseudo card number (not Luhn-valid, for demo)
	return "".join(str(randint(0, 9)) for _ in range(16))


def generate_cvv() -> str:
	return "".join(str(randint(0, 9)) for _ in range(3))


@router.post("", response_model=CardOut, status_code=status.HTTP_201_CREATED)
def issue_card(payload: CardCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
	rate_limiter.check(f"card:{current_user.id}")
	account = db.query(Account).filter(Account.id == payload.account_id).first()
	if not account:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")
	if account.user_id != current_user.id:
		raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to issue card for this account")
	if account.status != AccountStatus.active:
		raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Account is not active")
	card_number = generate_card_number()
	while db.query(Card).filter(Card.card_number == card_number).first():
		card_number = generate_card_number()
	card = Card(
		account_id=account.id,
		card_number=card_number,
		card_type=payload.card_type,
		cvv=generate_cvv(),
		expiry_date=date.today() + timedelta(days=365 * 3),
		credit_limit=payload.credit_limit,
		status=CardStatus.active,
	)
	db.add(card)
	db.commit()
	db.refresh(card)
	return card


@router.get("/{card_id}", response_model=CardOut)
def get_card(card_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
	card = db.query(Card).filter(Card.id == card_id).first()
	if not card:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Card not found")
	account = db.query(Account).filter(Account.id == card.account_id).first()
	if not account or account.user_id != current_user.id:
		raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to view this card")
	return card


