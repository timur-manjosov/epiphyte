"""Run one synthetic offline profile or verify an existing package.

    python -I -B scripts/lucent_lab.py smoke ../quick
    python -I -B scripts/lucent_lab.py check ../quick --expect SHA256

Use a new path outside the source trees. Never provide a database or credentials.
See docs/LAB.md for the two trusted Git exports, bounds and comparison procedure.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from lab import control, nord, offline, runner, stress
from lab.control import Report


def _run(profile: str, reverse: bool, out: Path, base: Path | None, legacy: Path | None) -> Report:
    if profile == "migration":
        if not base or not legacy:
            raise ValueError("Migration needs both --nord and --vesper")
    elif legacy or (base and profile not in runner.PAIRED):
        raise ValueError("These source options do not apply to this profile")
    if out.is_symlink() or out.exists() or not out.parent.is_dir():
        raise ValueError("Supply a new output directory under an existing parent")
    if base:
        base = control.vesper(base)
    if legacy:
        legacy = nord.pin(legacy)
    out = out.resolve()
    if any(p and out.is_relative_to(p) for p in (offline.ROOT, base, legacy)):
        raise ValueError("Keep results outside the source trees")
    from lab import records

    roles = ["vesper", "candidate"] if profile in runner.PAIRED and base else ["candidate"]
    jobs = list(stress.CASES) if profile == "stress" else [profile]
    if reverse:
        roles.reverse()
        jobs.reverse()
    evidence: Report = dict(profile=profile)
    observations: Report = {}
    start = runner.checkout()
    with offline.work(out.parent) as stage:
        for role in roles:
            folder = stage / role
            folder.mkdir()
            stages: Report = {}
            samples: Report = {}
            trials: Report = {}
            arm: Report = dict(samples=samples, trials=trials)
            for job in jobs:
                print(f"{role} / {job}", file=sys.stderr, flush=True)
                root = base if role == "vesper" or profile == "migration" else None
                report = runner.launch(job, folder, reverse, root, legacy)
                if arm.setdefault("edition", report["edition"]) != report["edition"]:
                    raise ValueError("Different sources across jobs")
                stages[job] = report["observations"]
                samples.update(report["evidence"]["samples"])
                trials.update(report["evidence"]["trials"])
            evidence[role] = arm
            observations[role] = stages
        if start != runner.checkout() or not all(
            evidence["candidate"]["edition"][k] == v for k, v in start.items()
        ):
            raise ValueError("Candidate changed during experiment")
        records.write(stage, evidence, observations)
        records.check(stage)
        # Exclusive reservation after all work, even for an empty target.
        # Move on the same filesystem and publish the manifest last.
        out.mkdir(mode=0o700)
        for file in sorted(stage.iterdir(), key=lambda f: f.name == "manifest.json"):
            file.rename(out / file.name)
    return records.check(out)


def main() -> int:
    """Exit 0 for passed checks, 2 for invalid or incomplete work and 3 for a held comparison."""
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("profile", choices=(*runner.PROFILES, "check"))
    parser.add_argument("directory", type=Path)
    parser.add_argument("--vesper", type=Path, help="clean trusted d0a5eb0 source export")
    parser.add_argument("--nord", type=Path, help="clean trusted 85070cc source export, migration only")
    parser.add_argument("--perturb", action="store_true", help="vary startup hash, timezone, RNG and order")
    parser.add_argument("--expect", help="require an independent stable SHA-256 reference on check")
    args = parser.parse_args()
    try:
        offline.isolate()
        os.umask(0o077)
        if args.profile == "check":
            from lab import records

            if args.vesper or args.nord or args.perturb:
                raise ValueError("Verification needs only the directory and optional --expect")
            result = records.check(args.directory, args.expect)
        else:
            if args.expect is not None:
                raise ValueError("Use --expect with check")
            result = _run(args.profile, args.perturb, args.directory, args.vesper, args.nord)
    except (
        OSError,
        ValueError,
        TypeError,
        KeyError,
        IndexError,
        RuntimeError,
        subprocess.SubprocessError,
    ) as error:
        print(f"Laboratory incomplete. {error}", file=sys.stderr)
        return 2
    print(result["profile"], result["reference"], result["checks"])
    if result["hold"]:
        print("Investigation required. See matrix.csv", file=sys.stderr)
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
