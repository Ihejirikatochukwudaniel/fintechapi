from decimal import Decimal
from random import randint
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..config import settings
from ..database import get_db
from ..models import Account, User, AccountStatus
from ..schemas import AccountCreate, AccountOut, BalanceOut
from ..dependencies import get_current_user

router = APIRouter(prefix=f"{settings.API_PREFIX}/accounts", tags=["Accounts"])


def generate_account_number() -> str:
	return "".join(str(randint(0, 9)) for _ in range(12))


@router.post("", response_model=AccountOut, status_code=status.HTTP_201_CREATED)
def create_account(payload: AccountCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
	# ensure unique account number
	account_number = generate_account_number()
	while db.query(Account).filter(Account.account_number == account_number).first():
		account_number = generate_account_number()
	account = Account(
		user_id=current_user.id,
		account_number=account_number,
		account_type=payload.account_type,
		balance=Decimal("0.00"),
		currency=payload.currency,
		status=AccountStatus.active,
	)
	db.add(account)
	db.commit()
	db.refresh(account)
	return account


@router.get("/{account_id}", response_model=AccountOut)
def get_account_details(account_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
	account = db.query(Account).filter(Account.id == account_id).first()
	if not account:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")
	if account.user_id != current_user.id:
		raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to view this account")
	return account


@router.get("/{account_id}/balance", response_model=BalanceOut)
def get_balance(account_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
	account = db.query(Account).filter(Account.id == account_id).first()
	if not account:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")
	if account.user_id != current_user.id:
		raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to view this account")
	return BalanceOut(account_id=account.id, balance=account.balance, currency=account.currency)


