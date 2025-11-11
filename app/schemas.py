from datetime import datetime, date
from typing import Optional, List
from pydantic import BaseModel, EmailStr, constr, condecimal, Field

from .models import AccountType, AccountStatus, TransactionType, CardType, CardStatus, LoanStatus


# Auth
class Token(BaseModel):
	access_token: str
	token_type: str = "bearer"


class TokenPayload(BaseModel):
	sub: int
	exp: int


# Users
class UserBase(BaseModel):
	email: EmailStr
	full_name: str
	phone: Optional[str] = None


class UserCreate(UserBase):
	password: constr(min_length=8)


class UserLogin(BaseModel):
	email: EmailStr
	password: str


class UserOut(UserBase):
	id: int
	created_at: datetime

	class Config:
		from_attributes = True


# Accounts
class AccountCreate(BaseModel):
	account_type: AccountType
	currency: str = "USD"


class AccountOut(BaseModel):
	id: int
	user_id: int
	account_number: str
	account_type: AccountType
	balance: condecimal(max_digits=18, decimal_places=2)
	currency: str
	status: AccountStatus
	created_at: datetime

	class Config:
		from_attributes = True


class BalanceOut(BaseModel):
	account_id: int
	balance: condecimal(max_digits=18, decimal_places=2)
	currency: str


# Transactions
class TransferRequest(BaseModel):
	from_account_id: int
	to_account_id: int
	amount: condecimal(gt=0, max_digits=18, decimal_places=2)
	description: Optional[str] = None


class DepositRequest(BaseModel):
	account_id: int
	amount: condecimal(gt=0, max_digits=18, decimal_places=2)
	description: Optional[str] = None


class WithdrawRequest(BaseModel):
	account_id: int
	amount: condecimal(gt=0, max_digits=18, decimal_places=2)
	description: Optional[str] = None


class TransactionOut(BaseModel):
	id: int
	from_account_id: Optional[int]
	to_account_id: Optional[int]
	amount: condecimal(max_digits=18, decimal_places=2)
	transaction_type: TransactionType
	status: str
	description: Optional[str]
	timestamp: datetime

	class Config:
		from_attributes = True


class PaginatedTransactions(BaseModel):
	total: int
	limit: int
	offset: int
	items: List[TransactionOut]


# Cards
class CardCreate(BaseModel):
	account_id: int
	card_type: CardType
	credit_limit: Optional[condecimal(ge=0, max_digits=18, decimal_places=2)] = None


class CardOut(BaseModel):
	id: int
	account_id: int
	card_number: str
	card_type: CardType
	cvv: str
	expiry_date: date
	credit_limit: Optional[condecimal(max_digits=18, decimal_places=2)] = None
	status: CardStatus

	class Config:
		from_attributes = True


# Loans
class LoanApply(BaseModel):
	amount: condecimal(gt=0, max_digits=18, decimal_places=2)
	interest_rate: condecimal(gt=0, max_digits=5, decimal_places=2)  # APR percent
	term_months: int = Field(gt=0)


class LoanOut(BaseModel):
	id: int
	user_id: int
	amount: condecimal(max_digits=18, decimal_places=2)
	interest_rate: condecimal(max_digits=5, decimal_places=2)
	term_months: int
	monthly_payment: condecimal(max_digits=18, decimal_places=2)
	status: LoanStatus
	disbursed_at: Optional[datetime]

	class Config:
		from_attributes = True


