PY      := .venv/bin/python
MANIM   := .venv/bin/manim
QUALITY ?= -qh   # -ql (snel) | -qm (720p) | -qh (1080p)

.PHONY: all setup assets chart video deck preview clean

all: assets video deck

setup:
	python3 -m venv .venv
	.venv/bin/pip install -r requirements.txt

assets:
	cd src && ../$(PY) illustrations.py && ../$(PY) make_chart.py

video: assets
	$(MANIM) $(QUALITY) --media_dir build/media animation/cpu_overheat.py CpuOverheat

deck: assets
	cd src && ../$(PY) build_deck.py

# PDF-voorbeeld van het deck via LibreOffice (Morph en video werken alleen in PowerPoint)
preview: deck
	soffice --headless --convert-to pdf --outdir build build/cpu_overheat.pptx

clean:
	rm -rf build
