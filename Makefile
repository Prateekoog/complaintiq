# make all    build data, database and reports, then test (about a minute)
# make score  re-check the method on 80 simulated banks (a few minutes)
PY = PYTHONPATH=src .venv/bin/python
DB = complaintiq

all: data db report test

setup:
	uv venv --python 3.13 .venv
	uv pip install -r requirements.txt --python .venv/bin/python
	createdb $(DB) || true

data:
	$(PY) -m complaintiq.generate data

db:
	for f in sql/0*.sql; do psql -d $(DB) -q -v ON_ERROR_STOP=1 -f $$f || exit 1; done

report:
	$(PY) -m complaintiq.report

score:
	$(PY) -m complaintiq.score 40

test:
	$(PY) -m pytest -q

.PHONY: all setup data db report score test
