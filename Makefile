topsrc = ./
prefix = /usr/local
datarootdir = ${prefix}/share

MAKE = make
GRETLCLI = ${prefix}/bin/gretlcli

PKG = BACE
PKGSRC = $(topsrc)

vpath %.inp $(PKGSRC)
vpath %.spec $(PKGSRC)

all: $(PKG).gfn pdfdoc $(PKG).zip

$(PKG).gfn: pkg.inp library_BACE.inp $(PKG).spec $(wildcard src/*.inp)
	$(GRETLCLI) -t pkg.inp

$(PKG).zip: $(PKG).gfn pdfdoc
	echo makepkg $(PKG).zip | $(GRETLCLI) -t -

.PHONY : pdfdoc test test-ukm1 release-examples release-check clean distclean

test:
	python3 tests/run_regressions.py --gretl "$(GRETLCLI)"

test-ukm1:
	python3 tests/run_regressions.py --gretl "$(GRETLCLI)" --ukm1

release-examples: $(PKG).gfn
	python3 tests/regenerate_examples.py --gretl "$(GRETLCLI)"

release-check:
	python3 tests/regenerate_examples.py --verify
	python3 tests/run_package_smoke.py --gretl "$(GRETLCLI)"

pdfdoc:
	@$(MAKE) -C doc

clean: 
	@rm -f $(PKG).gfn $(PKG).xml $(PKG).zip

distclean: 
	@rm -f $(PKG).gfn $(PKG).xml $(PKG).zip
	@rm -f *.pdf test.out
	@$(MAKE) -C doc clean

