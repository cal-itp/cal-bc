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

test: tailwind-build
	uv run manage.py test

playwright:
	uv run playwright install chromium
