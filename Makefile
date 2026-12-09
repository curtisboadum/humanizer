PY ?= python3

.PHONY: all test links check demo clean

all: check

test:
	$(PY) -m unittest discover -s tests -v

links:
	$(PY) _tools/links.py .

check: test links
	@bash scripts/check.sh

demo:
	@bash scripts/demo.sh

clean:
	@find . -name __pycache__ -type d -prune -exec rm -rf {} + 2>/dev/null || true
	@find . -name '.pytest_cache' -type d -prune -exec rm -rf {} + 2>/dev/null || true
