.PHONY: all venv install db run clean

VENV := venv
PYTHON := $(VENV)/bin/python
PIP := $(VENV)/bin/pip
UVICORN := $(VENV)/bin/uvicorn

# Default target
all: run

# Create virtual environment
$(VENV)/bin/activate:
	python3 -m venv $(VENV)

venv: $(VENV)/bin/activate

# Install dependencies
install: venv
	$(PIP) install -r requirements.txt

# Start database
db:
	@docker start jobmatch_db || docker run --name jobmatch_db -e POSTGRES_USER=user -e POSTGRES_PASSWORD=password -e POSTGRES_DB=jobmatch -p 5433:5432 -d postgres:15

# Run application
run: install
	@echo "Starting application..."
	$(UVICORN) app.api.main:app --reload --host 0.0.0.0 --port 8000

# Clean up
clean:
	rm -rf $(VENV)
	find . -type f -name '*.pyc' -delete
	find . -type d -name '__pycache__' -delete
