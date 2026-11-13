#!/usr/bin/env python3
"""Verify local path and Git-tag installation in disposable consumers."""
import argparse
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blade", default="blade")
    parser.add_argument("--okkama", default="okkama")
    parser.add_argument("--cage", type=Path, required=True)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="ok-mail-install-") as directory:
        temp = Path(directory)
        package = temp / "package"
        shutil.copytree(ROOT, package, ignore=shutil.ignore_patterns(".git", "pkg", ".checks", "__pycache__", "blade.lock"))
        # Disposable fixture repository: no production commit or tag is changed.
        for command in [["git", "init", "-b", "main"], ["git", "add", "."], ["git", "-c", "user.name=Package fixture", "-c", "user.email=fixture@example.test", "commit", "-m", "Package installation fixture"], ["git", "tag", "v0.1.0"]]:
            subprocess.run(command, cwd=package, check=True, capture_output=True, timeout=30)
        for kind in ["path", "git"]:
            app = temp / kind
            (app / "src").mkdir(parents=True)
            shutil.copyfile(ROOT / "tests/consumer/src/main.ok", app / "src/main.ok")
            (app / "blade.toml").write_text('[module]\nname = "consumer"\nversion = "0.1.0"\n\n[dependencies]\nmailcompose = { ' + kind + ' = "../package", version = "0.1.0" }\n')
            subprocess.run([args.blade, "sync"], cwd=app, check=True, timeout=45)
            lock = (app / "blade.lock").read_bytes()
            shutil.rmtree(app / "pkg")
            subprocess.run([args.blade, "sync"], cwd=app, check=True, timeout=45)
            assert (app / "blade.lock").read_bytes() == lock, "locked sync changed the lock"
            assert (app / "pkg/mailcompose/src/compose.ok").read_bytes() == (ROOT / "src/compose.ok").read_bytes()
            assert not (app / "pkg/mailcompose/.git").exists()
            command = ["python3", str(args.cage.resolve()), "--cpu-seconds", "30", "--timeout", "45", "--memory-mb", "1024", "--", args.okkama, "run", str(app / "src/main.ok")]
            result = subprocess.run(command, cwd=temp, capture_output=True, text=True, timeout=60)
            assert result.returncode == 0, result.stdout + result.stderr
            assert result.stdout == "Installed package\n", result.stdout
            print(f"PASS {kind}: install, locked reinstall, external source-path import", flush=True)


if __name__ == "__main__":
    main()
