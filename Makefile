BLOOD ?= $(shell command -v blood 2>/dev/null || echo $(HOME)/.blood/bin/blood)
SAP_BIN := build/sap
SAP_NET_BIN := build/sap-net-boost
SAP_GUI_BIN := build/sap-gui

.PHONY: build check test verify profile db-sync db-sync-online install bench

build:
	@mkdir -p build
	cd blood && $(BLOOD) build sap.main --release -o ../$(SAP_BIN)
	cd blood && $(BLOOD) build sap_net_helper.main --release -o ../$(SAP_NET_BIN)
	cd blood && $(BLOOD) build sap_gui.main --release -o ../$(SAP_GUI_BIN)

check:
	./scripts/check.sh

test: build
	cd blood && $(BLOOD) test

verify:
	cd blood && $(BLOOD) test sap_core -k "verify:"
	cd blood && $(BLOOD) test sap_core -k "property:"

profile: build
	cd blood && $(BLOOD) profile sap.main --alloc --no-checksum -- run --dry-run --json 1091500

db-sync: build
	./$(SAP_BIN) db sync

db-sync-online: build
	./$(SAP_BIN) db sync --online

install: build
	./install.sh --with-auto-sync --with-proton-updater --with-online-db-sync --with-completions --with-man

bench: build
	@LC_ALL=C bash -euo pipefail -c ' \
	  measure() { \
	    local label="$$1" extra="$$2" vals=() t0 t1 ms; \
	    for _ in 1 2 3 4 5; do \
	      t0=$$(date +%s%N); \
	      if [[ -n "$$extra" ]]; then \
	        env "$$extra" ./$(SAP_BIN) run --dry-run --json 1091500 >/dev/null; \
	      else \
	        ./$(SAP_BIN) run --dry-run --json 1091500 >/dev/null; \
	      fi; \
	      t1=$$(date +%s%N); \
	      ms=$$(awk -v a="$$t0" -v b="$$t1" "BEGIN { printf \"%.2f\", (b - a) / 1000000 }"); \
	      vals+=("$$ms"); \
	    done; \
	    local med=$$(printf "%s\n" "$${vals[@]}" | sort -n | sed -n "3p"); \
	    echo "$$label (ms): [$${vals[*]}] median=$${med}ms"; \
	  }; \
	  measure COLD "SAP_NO_CACHE=1"; \
	  measure WARM "" \
	'
