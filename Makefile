BLOOD ?= $(shell command -v blood 2>/dev/null || echo $(HOME)/.blood/bin/blood)
SAP_BIN := build/sap

.PHONY: build check test verify profile db-sync install bench

build:
	@mkdir -p build
	cd blood && $(BLOOD) build sap.main --release -o ../$(SAP_BIN)

check:
	./scripts/check.sh

test:
	cd blood && $(BLOOD) test

verify:
	cd blood && $(BLOOD) test sap_core -k "verify:"
	cd blood && $(BLOOD) test sap_core -k "property:"

profile: build
	cd blood && $(BLOOD) profile sap.main --alloc --no-checksum -- run --dry-run --json 1091500

db-sync: build
	./$(SAP_BIN) db sync

install: build
	./install.sh --with-auto-sync --with-proton-updater --with-completions --with-man

bench: build
	@python3 -c 'import os, statistics, subprocess, time; \
	run=lambda e: [((t0:=time.perf_counter()), subprocess.run(["./build/sap","run","--dry-run","--json","1091500"], env={**os.environ,**e}, capture_output=True, check=True), (time.perf_counter()-t0)*1000.0)[2] for _ in range(5)]; \
	c=run({"SAP_NO_CACHE":"1"}); w=run({}); \
	print(f"COLD (ms): {[round(x,2) for x in c]} median={statistics.median(c):.2f}ms"); \
	print(f"WARM (ms): {[round(x,2) for x in w]} median={statistics.median(w):.2f}ms")'
