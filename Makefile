BOARD := rru2-rf-sx1255

# The same image as in .github/workflows/build.yml.
DOCKER_IMAGE ?= ghcr.io/slintak/kicad-builder:10.0.8-1.0.6

include lib/make/board.mk

# The JLCPCB panel (panel.json, kicad-fab.toml) is made by kicad-fab in the
# kicad-builder image, because it needs KiKit for KiCad 10.
FAB_IMAGE ?= $(DOCKER_IMAGE)

.PHONY: panel
panel:
	docker run --rm -v "$(CURDIR)":"$(CURDIR)" -w "$(CURDIR)" -u "$$(id -u):$$(id -g)" \
		-e HOME=/tmp $(FAB_IMAGE) kicad-fab panel --out $(CURDIR)/$(OUT) .
