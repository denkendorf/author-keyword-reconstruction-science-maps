"""Check the public replication archive and replay published tables offline.

The authoritative calculations are the archived study scripts. This launcher
validates integrity, runs them on a private temporary copy and compares output.
"""
import argparse
from hashlib import sha256
from importlib.metadata import PackageNotFoundError, version
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

BASE = Path(__file__).resolve().parent
ZIP = BASE / "07_LR_Science_Maps_Replication_code_data.zip"
DIGESTS = {
    ZIP: "f2a439d84fe92ca2c323d098fe7b2930057e9764d04a24bbd02cb7e255d6c065",
}


def check_file(path, expected):
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"SHA-256 mismatch for {path.name}")


def verify_manifest(folder, size):
    lines = (folder / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()
    if len(lines) != size:
        raise ValueError(f"Expected {size} entries in {folder}/SHA256SUMS.txt")
    for line in lines:
        digest, name = line.split(maxsplit=1)
        check_file(folder / name, digest)


def compare(newdir, reference, count):
    files = sorted(newdir.iterdir())
    if len(files) != count:
        raise ValueError(f"Expected {count} files in {newdir}")
    for new in files:
        if new.read_bytes() != (reference / new.name).read_bytes():
            raise ValueError(f"Recomputed file differs from the archived copy: {new.name}")
    return count


def verify(tmp, full, workers):
    for path, digest in DIGESTS.items():
        check_file(path, digest)
    # Extract only the exact, known archive. Keep all original files untouched.
    with ZipFile(ZIP) as archive:
        archive.extractall(tmp)
    study = tmp / "supplement"
    verify_manifest(tmp, 57)
    verify_manifest(study / "S10_data", 3)
    print("Verified the public archive, 57 entries and the S10 manifest.", flush=True)
    if full:
        for name, pin in [("networkx", "3.6.1"), ("numpy", "2.4.6")]:
            if version(name) != pin:
                raise ValueError(f"Use {name}=={pin} for the full replay.")

    env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
    env.pop("PYTHONOPTIMIZE", None)

    def run(*args):
        print("\nRunning", *args, flush=True)
        subprocess.run([sys.executable, "-B", *args], cwd=study, env=env, check=True)

    run("verify_quantitative.py")
    run("verify_aggregate.py")
    run("additions.py")
    run("repeated/pair_checks.py")
    run("S10_data/verify_s10.py")
    n = 0
    if full:
        run("NMI_data/verify_nmi.py", "--export", "nmi_out")
        run("lexnet/fixed_holdout.py", "--export", "lexnet_out")
        run("period/period_replay.py", "--export", "period_out")
        run("period/check_p5.py")
        run("agg/aggregate.py", "--out", "aggregate_out")
        run("repeated/repeat_masks.py", "--workers", str(workers), "--out", "masks_out")
        run("repeated/pair_checks.py", "masks_out")
        n += compare(study / "nmi_out", study / "NMI_data", 3)
        n += compare(study / "lexnet_out", study / "lexnet", 4)
        n += compare(study / "period_out", study / "period", 3)
        n += compare(study / "aggregate_out", study / "agg/results", 5)
        n += compare(study / "masks_out", study / "repeated/results", 4)
    if full:
        print(f"\nPASS. {n} regenerated network files match the public archive byte for byte.")
    else:
        print("\nPASS. Quick numerical and aggregate checks completed.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true", help="Also recompute network results and 100 masks.")
    parser.add_argument("--workers", type=int, default=1, help="Worker processes for --full (default 1).")
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("--workers must be positive")
    try:
        with TemporaryDirectory(prefix="lr_maps_") as folder:
            verify(Path(folder), args.full, args.workers)
    except (OSError, ValueError, PackageNotFoundError, subprocess.CalledProcessError) as exc:
        raise SystemExit(f"Verification stopped. {exc}") from exc


if __name__ == "__main__":
    main()
