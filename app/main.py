from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .database import Base, engine
from .routers import users, accounts, transactions, cards, loans


def create_app() -> FastAPI:
	app = FastAPI(title=settings.APP_NAME, debug=settings.DEBUG)

	# CORS - open by default; adjust in production
	app.add_middleware(
		CORSMiddleware,
		allow_origins=["*"],
		allow_credentials=True,
		allow_methods=["*"],
		allow_headers=["*"],
	)

	# Include routers
	app.include_router(users.router)
	app.include_router(accounts.router)
	app.include_router(transactions.router)
	app.include_router(cards.router)
	app.include_router(loans.router)

	return app


app = create_app()

# Ensure tables are created if they don't exist
Base.metadata.create_all(bind=engine)


