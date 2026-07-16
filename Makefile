.PHONY: web bot both test migrate seed backup

web:
	python run.py --mode web

bot:
	python -m telegram.bot_app

both:
	python run.py --mode both

test:
	pytest

migrate:
	python -c "from app import create_app; create_app()"

seed:
	python scripts/seed.sh

backup:
	python scripts/backup.sh
