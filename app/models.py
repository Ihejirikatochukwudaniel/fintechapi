from datetime import datetime, date
from enum import Enum
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Numeric, Enum as SAEnum, Text, Date, Boolean
from sqlalchemy.orm import relationship

from .database import Base


class AccountType(str, Enum):
	savings = "savings"
	checking = "checking"


class TransactionType(str, Enum):
	transfer = "transfer"
	deposit = "deposit"
	withdrawal = "withdrawal"


class AccountStatus(str, Enum):
	active = "active"
	frozen = "frozen"
	closed = "closed"


class CardType(str, Enum):
	debit = "debit"
	credit = "credit"


class CardStatus(str, Enum):
	active = "active"
	blocked = "blocked"
	closed = "closed"


class LoanStatus(str, Enum):
	pending = "pending"
	approved = "approved"
	rejected = "rejected"
	closed = "closed"


class User(Base):
	__tablename__ = "users"

	id = Column(Integer, primary_key=True, index=True)
	email = Column(String, unique=True, index=True, nullable=False)
	password_hash = Column(String, nullable=False)
	full_name = Column(String, nullable=False)
	phone = Column(String, nullable=True)
	created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

	accounts = relationship("Account", back_populates="user", cascade="all, delete-orphan")
	loans = relationship("Loan", back_populates="user", cascade="all, delete-orphan")


class Account(Base):
	__tablename__ = "accounts"

	id = Column(Integer, primary_key=True, index=True)
	user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
	account_number = Column(String, unique=True, index=True, nullable=False)
	account_type = Column(SAEnum(AccountType), nullable=False)
	balance = Column(Numeric(18, 2), default=0, nullable=False)
	currency = Column(String, default="USD", nullable=False)
	status = Column(SAEnum(AccountStatus), default=AccountStatus.active, nullable=False)
	created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

	user = relationship("User", back_populates="accounts")
	cards = relationship("Card", back_populates="account", cascade="all, delete-orphan")
	outgoing_transactions = relationship("Transaction", foreign_keys="Transaction.from_account_id", back_populates="from_account")
	incoming_transactions = relationship("Transaction", foreign_keys="Transaction.to_account_id", back_populates="to_account")


class Transaction(Base):
	__tablename__ = "transactions"

	id = Column(Integer, primary_key=True, index=True)
	from_account_id = Column(Integer, ForeignKey("accounts.id"), nullable=True, index=True)
	to_account_id = Column(Integer, ForeignKey("accounts.id"), nullable=True, index=True)
	amount = Column(Numeric(18, 2), nullable=False)
	transaction_type = Column(SAEnum(TransactionType), nullable=False)
	status = Column(String, default="completed", nullable=False)
	description = Column(Text, nullable=True)
	timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)

	from_account = relationship("Account", foreign_keys=[from_account_id], back_populates="outgoing_transactions")
	to_account = relationship("Account", foreign_keys=[to_account_id], back_populates="incoming_transactions")


class Card(Base):
	__tablename__ = "cards"

	id = Column(Integer, primary_key=True, index=True)
	account_id = Column(Integer, ForeignKey("accounts.id"), nullable=False, index=True)
	card_number = Column(String, unique=True, index=True, nullable=False)
	card_type = Column(SAEnum(CardType), nullable=False)
	cvv = Column(String, nullable=False)
	expiry_date = Column(Date, nullable=False)
	credit_limit = Column(Numeric(18, 2), nullable=True)
	status = Column(SAEnum(CardStatus), default=CardStatus.active, nullable=False)

	account = relationship("Account", back_populates="cards")


class Loan(Base):
	__tablename__ = "loans"

	id = Column(Integer, primary_key=True, index=True)
	user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
	amount = Column(Numeric(18, 2), nullable=False)
	interest_rate = Column(Numeric(5, 2), nullable=False)  # APR percent
	term_months = Column(Integer, nullable=False)
	monthly_payment = Column(Numeric(18, 2), nullable=False)
	status = Column(SAEnum(LoanStatus), default=LoanStatus.pending, nullable=False)
	disbursed_at = Column(DateTime, nullable=True)

	user = relationship("User", back_populates="loans")


