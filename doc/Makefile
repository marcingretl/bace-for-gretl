topsrc = ../../..
TEXDIR = $(topsrc)/doc/tex

PKG = BACE
DOCDIR = $(topsrc)/addons/$(PKG)/doc

PYTHON ?= python3
CHANGELOG_FLAGS ?=
SRCS = $(PKG).bib $(filter-out changelog.tex,$(wildcard *.tex)) changelog.tex $(wildcard PNG/*.png) ../examples/BACE_sample.txt

.PHONY: FORCE
.DEFAULT_GOAL := $(PKG).pdf

changelog.tex: ../CHANGELOG.md ../ChangeLog.txt generate_changelog.py FORCE
	$(PYTHON) generate_changelog.py $(CHANGELOG_FLAGS)

FORCE:


$(PKG).pdf: $(SRCS)
	@pdflatex $(PKG) && bibtex $(PKG) && pdflatex $(PKG) && pdflatex $(PKG)
	@if grep 'Rerun to get' $(PKG).log ; then pdflatex $(PKG) ; fi

clean:
	@rm -f *.log *.aux *.bbl *.blg *.toc *.out $(PKG).pdf changelog.tex
