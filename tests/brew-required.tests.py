"""Exercise required Homebrew sync through chezmoi without running Homebrew."""

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PLATFORMS = {"darwin": "macos", "linux": "linux"}
BREW = """#!/bin/bash
set -eu
[[ "${1:-}" == bundle ]] || exit 2
shift
action= file= no_upgrade=no
[[ -z "${HOMEBREW_BUNDLE_NO_UPGRADE:-}" ]] || no_upgrade=yes
for arg; do
    case "$arg" in
        check|install) action=$arg ;;
        --file=*) file=${arg#--file=} ;;
        --no-upgrade) no_upgrade=yes ;;
        *) exit 2 ;;
    esac
done
[[ -n "$action" && -f "$file" ]] || exit 2
printf '%s %s %s\n' "$action" "${file##*/}" "$no_upgrade" >> "$BREW_LOG"
if [[ "$action" == check ]]; then
    [[ "$BREW_STATE" == current || ( "$BREW_STATE" == outdated && "$no_upgrade" == yes ) ]]
elif [[ "$BREW_STATE" == failing ]]; then
    exit 1
fi
"""


class ApplyFixture:
    def __init__(self, directory, repo, platform):
        self.directory = directory
        self.platform = platform
        self.source = directory / "home"
        self.source.mkdir(parents=True)
        hooks = self.source / ".chezmoiscripts"
        hooks.mkdir()
        for path in (repo / "home/.chezmoiscripts").glob("*brew-required*.sh.tmpl"):
            shutil.copyfile(path, hooks / path.name)
        shutil.copyfile(repo / "home/.chezmoiignore.tmpl", self.source / ".chezmoiignore.tmpl")
        shutil.copytree(repo / "packages", directory / "packages")
        shutil.copytree(repo / "scripts", directory / "scripts")
        self.destination = directory / "destination"
        self.destination.mkdir()
        (self.source / "managed").write_text("managed\n")
        (directory / "config.toml").touch()
        bin_dir = directory / "bin"
        bin_dir.mkdir()
        brew = bin_dir / "brew"
        brew.write_text(BREW)
        brew.chmod(0o755)
        self.log = directory / "brew.log"
        self.env = {
            **os.environ,
            "PATH": f"{bin_dir}{os.pathsep}{os.defpath}",
            "BREW_LOG": str(self.log),
        }
        self.env.pop("HOMEBREW_BUNDLE_NO_UPGRADE", None)
        self.command = [
            shutil.which("chezmoi"), "--source", str(self.source),
            "--destination", str(self.destination), "--config", str(directory / "config.toml"),
            "--cache", str(directory / "cache"), "--persistent-state", str(directory / "state"),
            "--override-data", json.dumps({"chezmoi": {"os": platform}}),
            "--refresh-externals=never",
        ]

    def apply(self, state="current"):
        self.log.write_text("")
        result = subprocess.run(
            [*self.command, "apply", "--no-tty"],
            env={**self.env, "BREW_STATE": state}, text=True, capture_output=True, timeout=30,
        )
        calls = [tuple(line.split()) for line in self.log.read_text().splitlines()]
        return result.returncode, calls, result.stderr.strip()

    def change_manifest(self, manifest):
        with (self.directory / "packages" / manifest).open("a") as out:
            out.write("\n# Update the manifest hash.\n")

    def check_optional(self):
        self.log.write_text("")
        command = self.directory / "scripts" / f"install-{PLATFORMS[self.platform]}-apps.sh"
        result = subprocess.run(
            ["bash", command], env={**self.env, "BREW_STATE": "outdated"},
            text=True, capture_output=True, timeout=30,
        )
        calls = [tuple(line.split()) for line in self.log.read_text().splitlines()]
        manifests = ["Brewfile.optional"]
        if self.platform == "darwin":
            manifests.append("Brewfile.macos.optional")
        expected = [("install", manifest, "no") for manifest in manifests]
        return result.returncode == 0 and calls == expected, (result.returncode, calls, result.stderr)


def probe(directory, repo, platform):
    checks = {}
    shared = "Brewfile.required"
    specific = f"Brewfile.{PLATFORMS[platform]}.required"
    opposite = "Brewfile.macos.required" if platform == "linux" else "Brewfile.linux.required"
    expected = {shared, specific}

    def record(name, passed, observed):
        checks[name] = {"pass": passed, "observed": observed}

    def covered(result):
        code, calls, _ = result
        return code == 0 and {manifest for _, manifest, _ in calls} == expected

    fresh = ApplyFixture(directory / "fresh", repo, platform)
    first = fresh.apply("missing")
    installs = [manifest for action, manifest, flag in first[1] if action == "install" and flag == "yes"]
    record("fresh_install", covered(first) and installs == [shared, specific], first)
    record("platform_selection", covered(first), first)
    unchanged = fresh.apply()
    managed = fresh.destination / "managed"
    record("unchanged_state", unchanged[:2] == (0, []) and
           managed.is_file() and managed.read_text() == "managed\n", unchanged)

    (fresh.destination / "local").write_text("local\n")
    fresh.change_manifest(shared)
    changed = fresh.apply("outdated")
    record("shared_manifest_change", covered(changed) and
           (fresh.destination / "local").read_text() == "local\n", changed)
    outdated_checks = [("check", manifest, "yes") for manifest in (shared, specific)]
    record("outdated_existing", changed[:2] == (0, outdated_checks), changed)

    fresh.change_manifest(opposite)
    opposite_change = fresh.apply()
    fresh.change_manifest(specific)
    platform_change = fresh.apply()
    record("platform_manifest_change", opposite_change[:2] == (0, []) and
           covered(platform_change), [opposite_change, platform_change])

    recovery = ApplyFixture(directory / "recovery", repo, platform)
    failure = recovery.apply("failing")
    retry = recovery.apply("missing")
    record("failed_install_recovery", failure[0] != 0 and
           any(action == "install" for action, _, _ in failure[1]) and covered(retry),
           [failure, retry])
    passed, observed = fresh.check_optional()
    record("optional_app_installer", passed, observed)
    return checks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=ROOT)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if not shutil.which("chezmoi"):
        parser.error("chezmoi is required")
    if Path("/home/linuxbrew/.linuxbrew/bin/brew").is_file():
        parser.error("run on a host without Homebrew at the Linux hook's absolute path")
    with tempfile.TemporaryDirectory(prefix="chezmoi-brew-") as tmp:
        directory = Path(tmp)
        results = {platform: probe(directory / platform, args.repo, platform) for platform in PLATFORMS}
        windows = ApplyFixture(directory / "windows", args.repo, "windows").apply("failing")
        for checks in results.values():
            checks["platform_selection"]["pass"] &= windows[:2] == (0, [])
            checks["platform_selection"]["windows"] = windows
    if args.json:
        print(json.dumps(results, indent=2))
    else:
        for platform, checks in results.items():
            for name, result in checks.items():
                detail = "" if result["pass"] else f" {result}"
                print(f"{platform} {name} {'PASS' if result['pass'] else 'FAIL'}{detail}")
    return 0 if all(result["pass"] for checks in results.values() for result in checks.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
