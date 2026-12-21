# SPDX-FileCopyrightText: 2026 Anna <cyber@sysrq.in>
# SPDX-License-Identifier: CC0-1.0

PLUGINS := bugzilla pgo pkgcheck repology
TEST_TARGETS := $(addprefix test-fw-,$(PLUGINS))
LINT_TARGETS := $(addprefix lint-fw-,$(PLUGINS))

.PHONY: all test-all lint-all lint-all-reuse

all: test-all lint-all

test-all: $(TEST_TARGETS)

lint-all: $(LINT_TARGETS) lint-all-reuse

lint-all-reuse:
	reuse lint

test-fw-%:
	$(MAKE) -C find-work-$* test-all

lint-fw-%:
	$(MAKE) -C find-work-$* lint-all
