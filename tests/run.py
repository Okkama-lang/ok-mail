#!/usr/bin/env python3
"""Run package tests/examples with explicit isolation; no implicit host execution."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
TESTS = ["src/compose.ok", "tests/roundtrip.ok", "tests/invalid-input.ok", "tests/limits.ok"]
EXAMPLES = ["examples/text.ok", "examples/alternative.ok", "examples/attachment.ok"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--okkama", default="okkama")
    parser.add_argument("--cage", type=Path, required=True, help="Okkama checkout's caged.py")
    parser.add_argument("--docker-image", default="okkama-dev", help="Image containing JDK 22+")
    parser.add_argument("--engines", default="ir,sparrow,jvm")
    args = parser.parse_args()
    engines = args.engines.split(",")
    if set(engines) - {"ir", "sparrow", "jvm"}:
        parser.error("supported engines: ir,sparrow,jvm")
    records = []
    with tempfile.TemporaryDirectory(prefix="ok-mail-checks-") as scratch:
        for engine in engines:
            for relative in TESTS + EXAMPLES:
                source = ROOT / relative
                flags = ["--tests"] if relative in TESTS else []
                if engine == "jvm":
                    artifact = source.stem.replace("-", "_") + ".jar"
                    subprocess.run([args.okkama, "build", *flags, str(source), "--target", "jvm", "-o", str(Path(scratch) / artifact)], check=True, timeout=60)
                    command = ["docker", "run", "--rm", "--network", "none", "--cpus", "2", "--memory", "2g", "--pids-limit", "128", "-v", f"{scratch}:/checks:ro", "-w", "/tmp", args.docker_image, "java", "--enable-native-access=ALL-UNNAMED", "-jar", f"/checks/{artifact}"]
                else:
                    command = ["python3", str(args.cage.resolve()), "--cpu-seconds", "30", "--timeout", "45", "--memory-mb", "1024", "--", args.okkama, "run", "--engine", engine, *flags, str(source)]
                result = subprocess.run(command, capture_output=True, text=True, timeout=60)
                ok = result.returncode == 0
                if relative in EXAMPLES:
                    ok = ok and result.stdout == source.with_suffix(".expected").read_text()
                records.append({"engine": engine, "source": relative, "passed": ok, "stdout": result.stdout, "stderr": result.stderr})
                print(f"{'PASS' if ok else 'FAIL'} {engine} {relative}", flush=True)
                if not ok:
                    print(result.stdout + result.stderr)
        output = ROOT / ".checks"
        output.mkdir(exist_ok=True)
        (output / "results.json").write_text(json.dumps(records, indent=2) + "\n")
    raise SystemExit(0 if all(row["passed"] for row in records) else 1)


if __name__ == "__main__":
    main()
