import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT))

from app.database import Base, engine  # noqa: E402
from app import models  # noqa: E402, F401


def main():
	print("Initializing database and creating tables if not present...")
	Base.metadata.create_all(bind=engine)
	print("Done.")


if __name__ == "__main__":
	main()


