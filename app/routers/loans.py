from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..config import settings
from ..database import get_db
from ..models import Loan, User, LoanStatus
from ..schemas import LoanApply, LoanOut
from ..dependencies import get_current_user
from ..utils.rate_limit import InMemoryRateLimiter

router = APIRouter(prefix=f"{settings.API_PREFIX}/loans", tags=["Loans"])

rate_limiter = InMemoryRateLimiter(max_requests=5, window_seconds=60)


def calculate_monthly_payment(principal: Decimal, annual_rate_percent: Decimal, term_months: int) -> Decimal:
	# Convert annual percent to monthly rate as decimal
	r = (annual_rate_percent / Decimal("100")) / Decimal("12")
	if r == 0:
		pmt = principal / Decimal(term_months)
	else:
		# pmt = P * r * (1+r)^n / ((1+r)^n - 1)
		pow_val = (Decimal(1) + r) ** term_months
		pmt = principal * r * pow_val / (pow_val - Decimal(1))
	return pmt.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


@router.post("/apply", response_model=LoanOut, status_code=status.HTTP_201_CREATED)
def apply_loan(payload: LoanApply, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
	rate_limiter.check(f"loan:{current_user.id}")
	monthly_payment = calculate_monthly_payment(Decimal(payload.amount), Decimal(payload.interest_rate), payload.term_months)
	loan = Loan(
		user_id=current_user.id,
		amount=payload.amount,
		interest_rate=payload.interest_rate,
		term_months=payload.term_months,
		monthly_payment=monthly_payment,
		status=LoanStatus.pending,
		disbursed_at=None,
	)
	db.add(loan)
	db.commit()
	db.refresh(loan)
	return loan


@router.get("/{loan_id}", response_model=LoanOut)
def get_loan(loan_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
	loan = db.query(Loan).filter(Loan.id == loan_id).first()
	if not loan:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Loan not found")
	if loan.user_id != current_user.id:
		raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to view this loan")
	return loan


