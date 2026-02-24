.PHONY: build run dev test lint

build:
	docker-compose build

run:
	docker-compose up

dev-api:
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

dev-ui:
	streamlit run frontend/dashboard.py

test:
	pytest tests/

lint:
	black app/
	isort app/
