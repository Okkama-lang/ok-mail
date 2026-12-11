#!/usr/bin/env bash
# The package's checks with `okkama` and `blade` on PATH: format, lint and
# type-check, the module and suite tests, the examples against their expected
# output, and a clean Blade consumer (a copy of the package as a path
# dependency) through blade sync, build and run.
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
cd "$here"
okkama fmt --check src/*.ok tests/*.ok examples/*.ok
okkama lint src/compose.ok
okkama check src/compose.ok
for f in src/compose.ok tests/roundtrip.ok tests/invalid-input.ok tests/limits.ok; do
    echo "== $f"
    okkama run -t "$f"
done
for e in examples/*.ok; do
    echo "== $e"
    diff -u "${e%.ok}.expected" <(okkama run "$e")
done
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
mkdir -p "$work/mailcompose"
git ls-files -co --exclude-standard | rsync -a --files-from=- ./ "$work/mailcompose/"
cp -R tests/consumer "$work/consumer"
sed -i.bak 's#path = "../.."#path = "../mailcompose"#' "$work/consumer/blade.toml" && rm "$work/consumer/blade.toml.bak"
(cd "$work/consumer" && blade sync && blade build && blade run)
echo "all checks passed"
