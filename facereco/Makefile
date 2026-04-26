.PHONY: help venv install seed run dev import refresh sync-local docker-build docker-run docker-stop docker-logs clean

PY ?= .venv/bin/python
PIP ?= .venv/bin/pip
UVICORN ?= .venv/bin/uvicorn
HOST ?= 0.0.0.0
PORT ?= 8000
IMAGE ?= facereco:latest
CONTAINER ?= facereco

help:
	@echo "facereco targets:"
	@echo "  make install       create venv + install deps"
	@echo "  make run           start FastAPI on $(HOST):$(PORT)"
	@echo "  make dev           same as run, with --reload"
	@echo "  make seed          rebuild encodings.pkl from zouriga.png only"
	@echo "  make import        push Excel rows into Odoo (one-shot)"
	@echo "  make refresh       pull Odoo → rebuild encodings.pkl (via /refresh-odoo)"
	@echo "  make docker-build  build $(IMAGE)"
	@echo "  make docker-run    run $(CONTAINER) detached on :$(PORT)"
	@echo "  make docker-stop   stop + remove $(CONTAINER)"
	@echo "  make docker-logs   tail $(CONTAINER) logs"
	@echo "  make clean         remove venv + caches"

.venv/bin/python:
	python3 -m venv .venv
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt

venv: .venv/bin/python

install: venv

run: venv
	@test -f .env || (echo ".env missing — copy .env.example and fill it in" && exit 1)
	$(UVICORN) backend.app:app --host $(HOST) --port $(PORT)

dev: venv
	@test -f .env || (echo ".env missing — copy .env.example and fill it in" && exit 1)
	$(UVICORN) backend.app:app --host $(HOST) --port $(PORT) --reload

seed:
	$(PY) -c "import facereco; \
img=open('zouriga.png','rb').read(); \
n=facereco.replace_all_encodings([{'name':'FIRAS RIDENE (test)','employee_id':None,'image_bytes':img}]); \
print(f'seeded {n} encoding(s)')"

import:
	$(PY) import_employees.py

refresh:
	@curl -sS -X POST http://$(HOST):$(PORT)/refresh-odoo | python3 -m json.tool

docker-build:
	docker build -t $(IMAGE) .

docker-run:
	docker run -d --name $(CONTAINER) \
	  -p $(PORT):8000 \
	  --env-file .env \
	  -v $(PWD)/encodings.pkl:/app/encodings.pkl \
	  $(IMAGE)

docker-stop:
	-docker stop $(CONTAINER)
	-docker rm $(CONTAINER)

docker-logs:
	docker logs -f $(CONTAINER)

clean:
	rm -rf .venv __pycache__ */__pycache__ .pytest_cache
