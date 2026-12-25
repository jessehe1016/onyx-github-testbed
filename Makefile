.PHONY: test demo lint compile clean

PYTHON ?= python

test:
	$(PYTHON) -m unittest discover -s tests -v

demo:
	$(PYTHON) -m orderhub.cli demo

compile:
	$(PYTHON) -m compileall -q orderhub tests scripts

lint:
	$(PYTHON) -m compileall -q orderhub tests scripts

clean:
	rm -rf .venv __pycache__ */__pycache__ .pytest_cache build dist *.egg-info
