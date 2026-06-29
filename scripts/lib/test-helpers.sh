#!/usr/bin/env bash
# scripts/lib/test-helpers.sh
#
# Shared assertion helpers for e2e test scripts.
# Source this file from any test script:
#   source "$(dirname "${BASH_SOURCE[0]}")/lib/test-helpers.sh"

# ---------- color setup ---------------------------------------------------
if [ -t 1 ]; then
  C_GREEN=$'\033[32m'; C_RED=$'\033[31m'; C_YELLOW=$'\033[33m'
  C_DIM=$'\033[2m'; C_BOLD=$'\033[1m'; C_RST=$'\033[0m'
else
  C_GREEN=""; C_RED=""; C_YELLOW=""; C_DIM=""; C_BOLD=""; C_RST=""
fi

# ---------- counters ------------------------------------------------------
PASS=0
FAIL=0
FAILS=()

# ---------- output helpers ------------------------------------------------
pass()  { printf '  %s✓%s %s\n'   "$C_GREEN" "$C_RST" "$1"; PASS=$((PASS+1)); }
fail()  { printf '  %s✗%s %s\n'   "$C_RED"   "$C_RST" "$1"; FAIL=$((FAIL+1)); FAILS+=("$1"); }
note()  { printf '  %s•%s %s\n'   "$C_DIM"   "$C_RST" "$1"; }
step()  { printf '\n%s[%s]%s %s\n' "$C_BOLD"  "$1" "$C_RST" "$2"; }
skip()  { printf '  %s~%s %s %s(skipped)%s\n' "$C_YELLOW" "$C_RST" "$1" "$C_DIM" "$C_RST"; }

# ---------- assertion helpers ---------------------------------------------
# Each returns 0 on success, 1 on failure.
# Optional first argument: DRY_RUN flag (set to "1" to skip and mark as skipped)

assert_file() {
  local desc="$1" path="$2" dry="${3:-0}"
  if [ "$dry" = "1" ]; then skip "$desc"; return 0; fi
  if [ -f "$path" ]; then pass "$desc"; else fail "$desc (missing: $path)"; return 1; fi
}

assert_dir() {
  local desc="$1" path="$2" dry="${3:-0}"
  if [ "$dry" = "1" ]; then skip "$desc"; return 0; fi
  if [ -d "$path" ]; then pass "$desc"; else fail "$desc (missing: $path)"; return 1; fi
}

assert_no_dir() {
  local desc="$1" path="$2" dry="${3:-0}"
  if [ "$dry" = "1" ]; then skip "$desc"; return 0; fi
  if [ ! -d "$path" ]; then pass "$desc"; else fail "$desc (unexpected: $path)"; return 1; fi
}

assert_no_path() {
  local desc="$1" path="$2" dry="${3:-0}"
  if [ "$dry" = "1" ]; then skip "$desc"; return 0; fi
  if [ ! -e "$path" ]; then pass "$desc"; else fail "$desc (unexpected: $path)"; return 1; fi
}

assert_grep() {
  local desc="$1" pattern="$2" file="$3" dry="${4:-0}"
  if [ "$dry" = "1" ]; then skip "$desc"; return 0; fi
  if [ -f "$file" ] && grep -qE -- "$pattern" "$file"; then
    pass "$desc"
  else
    fail "$desc (pattern '$pattern' not found in $file)"
    return 1
  fi
}

# ---------- summary -------------------------------------------------------
print_summary() {
  local total=$((PASS + FAIL))
  printf '\n%sSummary:%s %d/%d passed' "$C_BOLD" "$C_RST" "$PASS" "$total"
  if [ "$FAIL" -gt 0 ]; then
    printf ', %s%d failed%s\n' "$C_RED" "$FAIL" "$C_RST"
    printf 'Failures:\n'
    for f in "${FAILS[@]}"; do printf '  - %s\n' "$f"; done
    return 1
  fi
  printf ' %s✓%s\n' "$C_GREEN" "$C_RST"
  return 0
}
