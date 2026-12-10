PYTEST_ARGS:=

migrate:
	uv run manage.py migrate

start:
	uv run manage.py runserver

worker:
	uv run manage.py db_async_worker

tailwind-build:
	uv run manage.py tailwind build

tailwind: tailwind-build
	uv run manage.py tailwind watch

clear:
	uv run manage.py clear_models

seed:
	uv run manage.py seed

playwright:
	uv run playwright install chromium

test: tailwind-build playwright
	uv run manage.py test -- $(PYTEST_ARGS)
