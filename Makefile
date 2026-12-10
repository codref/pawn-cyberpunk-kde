# Pawn Cyberpunk for KDE Plasma 6.
#
# From a fresh clone:
#   make install          check deps, build, install into your home, apply every layer
#   make sddm-install     also theme the login screen (asks for sudo)
#
# `make help` lists everything.

PY       ?= python3
LAYERS   ?=
# VARIANT=carbon applies the graphite, lower-contrast variant
VARIANT  ?=
VARIANT_FLAG := $(if $(VARIANT),--variant $(VARIANT),)
SDDM_SRC := build/sddm/pawn-cyberpunk
SDDM_DIR := /usr/share/sddm/themes/pawn-cyberpunk
SDDM_CONF := /etc/sddm.conf.d/zz-pawn-cyberpunk.conf
BINDIR   ?= $(HOME)/.local/bin
# the theme generator, for pawn-wallpaper --stylize when run from BINDIR
LIBDIR   ?= $(or $(XDG_DATA_HOME),$(HOME)/.local/share)/pawn-cyberpunk-kde
BINS     := pawn-wallpaper

.DEFAULT_GOAL := help
.PHONY: help install install-all deps deps-install build check install-files apply \
        restore uninstall bin-install bin-uninstall status sddm-preview sddm-install sddm-uninstall compare clean

help:
	@echo "Pawn Cyberpunk for KDE Plasma 6"
	@echo
	@echo "  make install         deps check + build + install + apply all layers (no root)"
	@echo "  make install-all     install, then the SDDM login theme (sudo)"
	@echo "  make deps            report missing packages"
	@echo "  make deps-install    sudo pacman -S --needed for the missing ones"
	@echo "  make apply LAYERS=\"colors plasma\"   apply some layers only"
	@echo "  make apply VARIANT=carbon   graphite variant, softer contrast (also: make install VARIANT=carbon)"
	@echo "                       layers: colors plasma kvantum aurorae konsole fonts icons wallpaper splash"
	@echo "  make restore         back to your settings from before the first apply"
	@echo "  make uninstall       restore, then remove the installed files"
	@echo "  make bin-install     put the pawn-wallpaper command in $(BINDIR)"
	@echo "  make bin-uninstall   remove it"
	@echo "  make status          what is installed and active"
	@echo "  make sddm-preview    try the login screen in a window"
	@echo "  make sddm-install    install + select the login theme (sudo)"
	@echo "  make sddm-uninstall  remove it (sudo)"
	@echo "  make check           validate SVGs, check the build is reproducible"
	@echo "  make compare         drift report against ../pawnai/portal (read-only)"
	@echo "  make clean           remove build/"

# --- the one-shot path ---------------------------------------------------
install: deps build install-files bin-install
	$(PY) tools/kde.py apply $(VARIANT_FLAG) $(LAYERS)
	@echo
	@echo "Pawn Cyberpunk is applied. Restart open apps to pick up the widget style."
	@echo "Login screen: make sddm-install   ·   undo: make restore"

install-all: install sddm-install

deps:
	@$(PY) tools/deps.py

deps-install:
	@$(PY) tools/deps.py --install

# --- pieces ----------------------------------------------------------------
build:
	$(PY) build.py

check: build
	@command -v xmllint >/dev/null || { echo "xmllint missing (pacman -S libxml2)"; exit 1; }
	@find build -name '*.svg' -print0 | xargs -0 -r xmllint --noout
	@for f in $$(find build -name '*.svgz'); do zcat $$f | xmllint --noout - || exit 1; done
	@sha256sum $$(find build -type f | sort) > .build.sha && $(PY) build.py >/dev/null && \
	  sha256sum $$(find build -type f | sort) | diff -q - .build.sha >/dev/null && echo "check: ok (valid, reproducible)"; \
	  rm -f .build.sha

install-files: build
	$(PY) tools/kde.py install

apply:
	$(PY) tools/kde.py apply $(VARIANT_FLAG) $(LAYERS)

restore:
	$(PY) tools/kde.py restore

uninstall: bin-uninstall
	$(PY) tools/kde.py uninstall

# --- commands --------------------------------------------------------------
bin-install: install-files
	@mkdir -p $(BINDIR) $(LIBDIR)/style
	@rm -rf $(LIBDIR)/pawnkde && cp -r pawnkde $(LIBDIR)/pawnkde && rm -rf $(LIBDIR)/pawnkde/__pycache__
	@cp style/tokens.json $(LIBDIR)/style/tokens.json
	@for b in $(BINS); do install -m 755 bin/$$b $(BINDIR)/$$b && echo "installed $(BINDIR)/$$b"; done
	@case ":$$PATH:" in *":$(BINDIR):"*) ;; *) echo "note: $(BINDIR) is not on your PATH";; esac

bin-uninstall:
	@for b in $(BINS); do rm -f $(BINDIR)/$$b; done
	@rm -rf $(LIBDIR)/pawnkde $(LIBDIR)/style
	@[ -d $(LIBDIR)/styled ] && echo "kept your stylized wallpapers in $(LIBDIR)/styled" || true

status:
	$(PY) tools/kde.py status

# --- login screen (system-wide) --------------------------------------------
sddm-preview: build
	sddm-greeter-qt6 --test-mode --theme $(CURDIR)/$(SDDM_SRC)

sddm-install: build
	@echo "Installing the SDDM theme to $(SDDM_DIR) (sudo)"
	sudo rm -rf $(SDDM_DIR)
	sudo cp -r $(SDDM_SRC) $(SDDM_DIR)
	printf '[Theme]\nCurrent=pawn-cyberpunk\n' | sudo tee $(SDDM_CONF) >/dev/null
	@echo "Selected in $(SDDM_CONF). Undo: make sddm-uninstall"

sddm-uninstall:
	sudo rm -rf $(SDDM_DIR) $(SDDM_CONF)
	@echo "Removed. SDDM falls back to the theme set in your other /etc/sddm.conf.d files."

# --- maintenance -------------------------------------------------------------
compare:
	$(PY) tools/compare_portal.py

clean:
	rm -rf build
