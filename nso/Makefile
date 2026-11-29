# Build every service package (needs a sourced NSO install: source ~/nso/ncsrc)
PACKAGES := $(wildcard packages/*)

all:
	@for p in $(PACKAGES); do echo "== $$p"; $(MAKE) -C $$p/src || exit 1; done

clean:
	@for p in $(PACKAGES); do $(MAKE) -C $$p/src clean; done

# Offline YANG check with pyang and minimal stand-ins for the NSO modules (no NSO needed)
lint:
	pyang --strict -p test/yang-stubs packages/*/src/yang/*.yang
	xmllint --noout packages/*/templates/*.xml packages/*/package-meta-data.xml

.PHONY: all clean lint
