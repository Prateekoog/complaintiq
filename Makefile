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
	$(PY) -m complaintiq.text.report
	$(PY) -m complaintiq.text.themes_report

score:
	$(PY) -m complaintiq.score 40

# Needs three CFPB archive files in data/external/cfpb. See docs/CLASSIFIER_PLAN.md.
text:
	$(PY) -m complaintiq.text.load
	$(PY) -m complaintiq.text.prepare
	$(PY) -m complaintiq.text.train

# Uses the output of `make text`. The planted test runs once and then refuses, so its score cannot be tuned.
themes:
	$(PY) -m complaintiq.text.themes
	$(PY) -m complaintiq.text.themes_run

test:
	$(PY) -m pytest -q

.PHONY: all setup data db report score text themes test
