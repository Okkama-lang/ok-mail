# Verification

Use an installed Okkama/Blade 0.5.4 toolchain and its bundled std. Do not silently
mix installed and development std versions. Override `OKKAMA_STDLIB_DIR` only for
an explicit compatibility run. No test sends email or connects to a service.

## Test and example runner

```sh
python3 tests/run.py --cage /path/to/okkama/okkama-rs/tools/new-runtime/caged.py
```

IR and Sparrow run one module at a time inside the macOS cage with CPU, memory
and time limits, no network and no child processes. JVM artifacts are built
with the same compiler and run in Docker (`okkama-dev`, JDK 22+) without network,
with 2 CPUs, 2 GiB and 128 PIDs. Use `--docker-image IMAGE` to select another JDK
image. `--engines ir,sparrow` selects a partial local check, not the full matrix.
The runner fails on any unsuccessful module or mismatched example output and
writes ignored `.checks/results.json`. Examples fix their clock/random so expected
output is stable. The default-provider test separately checks real clock/random.

## Blade integration

```sh
python3 tests/package.py --cage /path/to/okkama/okkama-rs/tools/new-runtime/caged.py
```

This creates disposable source/consumer repositories, tests `path` and tagged
local Git installation, deletes only the temporary installed `pkg/`, repeats
locked sync, compares source/lock bytes and runs a consumer from an unrelated
working directory in the cage. It does not tag or change the real repository.
All Git operations are local; no network is needed.

`tests/consumer/` is the equivalent inspectable fixture. Copy it to a temporary
directory and point its path dependency at this checkout rather than installing
dependencies inside the source tree.

## Coverage

| File | Assertions |
|---|---|
| src/compose.ok | public attachment behavior; empty-recipient error |
| tests/roundtrip.ok | exact plain wire golden; UTF-8/newlines; MIME layout; all 256 bytes; empty/duplicate/Unicode/quoted names; extra headers; clock flooring; lazy stable snapshot; changing recipient sequence; collision recovery; real default providers |
| tests/invalid-input.ok | header injection; reserved headers; duplicate singleton headers; malformed addresses/media; unsupported structured media; collision exhaustion (33 observed random calls); provider error identity; wrong random byte count |
| tests/limits.ok | exact wire limit/one less; part/depth bounds; headers/line bounds; aggregate attachment limit |
| examples/*.ok | text, alternative and combined attachment; exact .expected output |
| tests/package.py | local/Git install and locked reinstall; isolated consumer import |

Round-trip checks inspect decoded bytes and tree structure. An independent exact
wire golden prevents relying only on agreement between std writer and parser.
All examples and tests must pass on IR, Sparrow and JVM before tagging a release.

## Release procedure

1. Run formatter/checker and both runners; inspect `.checks/results.json`.
2. Confirm `blade.toml` version, changelog and intended `vX.Y.Z` tag agree.
3. Commit reviewed source, tests and docs. Never include `.checks`, generated
   artifacts or installed `pkg/` directories.
4. Push the package and annotated release tag; verify `blade add mailcompose URL
   VERSION` from a fresh external consumer.
5. Record toolchain versions and outcomes in the GitHub release and task tracker.

No automatic installation hooks or CI workflow that downloads an unpinned
compiler are included. The explicit runner is the validation entry point until
the organization establishes a pinned toolchain workflow.
