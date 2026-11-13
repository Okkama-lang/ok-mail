# v0.1.0 verification record

Verified on 2026-11-13 with installed Okkama **0.5.4**, Blade **0.5.4** and their
bundled standard library. macOS arm64 IR/Sparrow executions used the Okkama cage;
JVM artifacts were built by that same compiler and run under Docker's OpenJDK
25.0.5 with no network, 2 CPUs, 2 GiB memory and a 128-process limit.

| Check | Result |
|---|---|
| Inline and integration tests | 22/22 on IR, 22/22 on Sparrow, 22/22 on JVM |
| Executable examples | 3/3 exact expected outputs on each engine |
| Source formatting/checking | passed |
| Local path package | install, locked reinstall and consumer import passed |
| Tagged local Git package | install, locked reinstall and consumer import passed |
| Main Okkama working tree | unchanged |

The public entry point and tests also received an earlier development-stdlib
check; the release acceptance above uses the installed 0.5.4 std. The pre-existing
Linux Okkama executable in a local Docker volume was too old for constructor
defaults, so it was not used for the JVM acceptance run.

Reproduce with `tests/run.py` and `tests/package.py` as described in
[testing.md](testing.md). Machine-local logs are generated under `.checks/` and
are not release source. Performance benchmarks were not run; this release makes
no speed or memory improvement claim against manually composed std MIME trees.
