#!/usr/bin/env python3
"""Read-only source checks for the project-owned Spec Kit/SSSF integration."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def main():
    baseline = json.loads((ROOT / "scripts/delivery-integration-baseline.json").read_text())
    for relative, expected in baseline["core_files"].items():
        path = ROOT / relative
        require(path.is_file() and not path.is_symlink(), "missing/unsafe core file: " + relative)
        require(hashlib.sha256(path.read_bytes()).hexdigest() == expected,
                "unreviewed core integration change: " + relative)
    result = subprocess.run(["specify", "integration", "status", "--json"],
                            cwd=ROOT, capture_output=True, text=True, timeout=30)
    status = json.loads(result.stdout)
    require(result.returncode == 0 and status["status"] in {"ok", "warning"}, "Spec Kit status failed")
    for key in ("missing_managed_files", "invalid_manifest_paths", "unchecked_manifests"):
        require(status.get(key, 0) == 0, "Spec Kit integrity failure: " + key)
    registry = ROOT / ".specify/extensions/.registry"
    extensions = json.loads(registry.read_text()).get("extensions", {}) if registry.exists() else {}
    require("ringer-delivery" not in extensions, "retired delivery extension is registered")
    hooks = ROOT / ".specify/extensions.yml"
    require(not hooks.exists() or not re.search(r"ringer-delivery", hooks.read_text()),
            "retired delivery hook remains")
    registry = ROOT / ".specify/workflows/workflow-registry.json"
    workflows = json.loads(registry.read_text()).get("workflows", {}) if registry.exists() else {}
    for name in ("sol-luna-delivery", "ringer-full-delivery"):
        require(name not in workflows, "retired delivery workflow is registered: " + name)
    for relative in (".specify/extensions/ringer-delivery", ".specify/workflows/sol-luna-delivery",
                     ".specify/workflows/ringer-full-delivery",
                     ".agents/skills/speckit-ringer-delivery-prepare",
                     ".agents/skills/speckit-ringer-delivery-run"):
        require(not (ROOT / relative).exists(), "retired delivery files remain: " + relative)
    sys.path.insert(0, str(ROOT / "adws"))
    from adw_modules.pin_check import require_clean
    require_clean(ROOT)
    for relative in (".agents/skills/delivery-classify/SKILL.md", ".agents/skills/quality-review/SKILL.md",
                     "third_party/sssf/LICENSE", "docs/spec-kit-sssf-delivery.md"):
        require((ROOT / relative).is_file(), "missing delivery support: " + relative)
    print("PASS: preserved Spec Kit core, retired hooks removed, pinned project SSSF factory")
    return 0

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print("FAIL: " + str(error), file=sys.stderr)
        raise SystemExit(1)
