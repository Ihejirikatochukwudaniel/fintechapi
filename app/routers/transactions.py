from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_, func

from ..config import settings
from ..database import get_db
from ..models import Account, Transaction, User, AccountStatus, TransactionType
from ..schemas import TransferRequest, DepositRequest, WithdrawRequest, TransactionOut, PaginatedTransactions
from ..dependencies import get_current_user
from ..utils.rate_limit import InMemoryRateLimiter

router = APIRouter(prefix=f"{settings.API_PREFIX}/transactions", tags=["Transactions"])

rate_limiter = InMemoryRateLimiter(
	max_requests=10,
	window_seconds=60,
)


def ensure_active(account: Account):
	if account.status != AccountStatus.active:
		raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Account is {account.status}, operation not allowed")


@router.post("/transfer", response_model=TransactionOut, status_code=status.HTTP_201_CREATED)
def transfer(payload: TransferRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
	rate_limiter.check(f"transfer:{current_user.id}")
	if payload.from_account_id == payload.to_account_id:
		raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot transfer to the same account")
	from_acc = db.query(Account).filter(Account.id == payload.from_account_id).with_for_update().first()
	to_acc = db.query(Account).filter(Account.id == payload.to_account_id).with_for_update().first()
	if not from_acc or not to_acc:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")
	if from_acc.user_id != current_user.id:
		raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to transfer from this account")
	ensure_active(from_acc)
	ensure_active(to_acc)
	if from_acc.balance < payload.amount:
		raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Insufficient balance")
	# Atomic transaction
	try:
		from_acc.balance = (Decimal(from_acc.balance) - Decimal(payload.amount)).quantize(Decimal("0.01"))
		to_acc.balance = (Decimal(to_acc.balance) + Decimal(payload.amount)).quantize(Decimal("0.01"))
		t = Transaction(
			from_account_id=from_acc.id,
			to_account_id=to_acc.id,
			amount=payload.amount,
			transaction_type=TransactionType.transfer,
			status="completed",
			description=payload.description,
		)
		db.add(t)
		db.commit()
		db.refresh(t)
		return t
	except Exception:
		db.rollback()
		raise


@router.post("/deposit", response_model=TransactionOut, status_code=status.HTTP_201_CREATED)
def deposit(payload: DepositRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
	rate_limiter.check(f"deposit:{current_user.id}")
	account = db.query(Account).filter(Account.id == payload.account_id).with_for_update().first()
	if not account:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")
	if account.user_id != current_user.id:
		raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to deposit to this account")
	ensure_active(account)
	try:
		account.balance = (Decimal(account.balance) + Decimal(payload.amount)).quantize(Decimal("0.01"))
		t = Transaction(
			from_account_id=None,
			to_account_id=account.id,
			amount=payload.amount,
			transaction_type=TransactionType.deposit,
			status="completed",
			description=payload.description,
		)
		db.add(t)
		db.commit()
		db.refresh(t)
		return t
	except Exception:
		db.rollback()
		raise


@router.post("/withdraw", response_model=TransactionOut, status_code=status.HTTP_201_CREATED)
def withdraw(payload: WithdrawRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
	rate_limiter.check(f"withdraw:{current_user.id}")
	account = db.query(Account).filter(Account.id == payload.account_id).with_for_update().first()
	if not account:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")
	if account.user_id != current_user.id:
		raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to withdraw from this account")
	ensure_active(account)
	if account.balance < payload.amount:
		raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Insufficient balance")
	try:
		account.balance = (Decimal(account.balance) - Decimal(payload.amount)).quantize(Decimal("0.01"))
		t = Transaction(
			from_account_id=account.id,
			to_account_id=None,
			amount=payload.amount,
			transaction_type=TransactionType.withdrawal,
			status="completed",
			description=payload.description,
		)
		db.add(t)
		db.commit()
		db.refresh(t)
		return t
	except Exception:
		db.rollback()
		raise


@router.get("/{account_id}/history", response_model=PaginatedTransactions)
def transaction_history(
	account_id: int,
	limit: int = Query(20, ge=1, le=100),
	offset: int = Query(0, ge=0),
	current_user: User = Depends(get_current_user),
	db: Session = Depends(get_db),
):
	account = db.query(Account).filter(Account.id == account_id).first()
	if not account:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")
	if account.user_id != current_user.id:
		raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to view this account")
	q = db.query(Transaction).filter(
		or_(Transaction.from_account_id == account_id, Transaction.to_account_id == account_id)
	).order_by(Transaction.timestamp.desc())
	total = q.count()
	items = q.limit(limit).offset(offset).all()
	return PaginatedTransactions(total=total, limit=limit, offset=offset, items=items)


