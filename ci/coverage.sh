#!/bin/sh
# Run the tests under coverage, and fail under 100%.
#
#     sh ci/coverage.sh
#
# Three of the four scripts are also tested as a person runs them - as a child
# process, through their `if __name__ == "__main__"` line - so a sitecustomize
# on PYTHONPATH starts coverage in each child and `coverage combine` merges the
# pieces. Everything in scripts/ is measured, imported by a test or not, so a
# new script with no test fails the gate instead of hiding.
#
# 100 is the whole rule: statements, branches and lines, with nothing excluded.
# A line no test reaches is rewritten so a test reaches it, mocked, or deleted
# when it is dead code - never named as an exception.
set -eu
root=$(cd "$(dirname "$0")/.." && pwd)
cd "$root"

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
export COVERAGE_FILE="$work/.coverage"

cat > "$work/sitecustomize.py" <<'PY'
import coverage

coverage.process_startup()
PY

cat > "$work/coverage.rc" <<'RC'
[run]
branch = True
source = scripts
parallel = True
relative_files = True

[report]
fail_under = 100
show_missing = True
RC

COVERAGE_PROCESS_START="$work/coverage.rc" PYTHONPATH="$work" \
    python3 -m coverage run --rcfile="$work/coverage.rc" -m unittest discover tests
python3 -m coverage combine --rcfile="$work/coverage.rc" --quiet
# The report is the gate below; the lcov file is the same numbers in a shape the coverage record
# can read. Written first so a run below 100 still leaves a figure to publish (Irvan, 28 December
# 2026: a red run should still publish and record its point).
mkdir -p coverage
python3 -m coverage lcov --rcfile="$work/coverage.rc" -o coverage/lcov.info --quiet
python3 -m coverage report --rcfile="$work/coverage.rc"
