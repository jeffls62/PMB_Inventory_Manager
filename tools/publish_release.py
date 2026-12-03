#!/usr/bin/env python3
"""Publish this version to the public releases repository (v50) - no GitHub Actions needed.

    python3 tools/publish_release.py <folder of the releases repository clone>

Copies the program, the user guide and the changelog into that folder and writes latest.json (version, date,
release notes from CHANGELOG.md, and a SHA-256 fingerprint of each file). Commit and push that folder; every
PMB Inventory Manager (the PMB computer overnight, laptops at start) then installs the new version by itself.
"""
import datetime
import hashlib
import json
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = ["beer_manager.py", "CHANGELOG.md", "docs/PMB_Inventory_Manager_Guide.pdf"]
README = """# PMB Inventory Manager - releases

This repository only holds the **released program** of PMB Inventory Manager (keg, inventory and profit
tracker for a PourMyBev tap wall): `beer_manager.py`, the user guide and the changelog, plus
`latest.json`, which installed copies read to update themselves. No data, passwords or keys are ever stored here.

- Current version: **{version}** ({date})
- What changed: [CHANGELOG.md](CHANGELOG.md)
- User guide: [docs/PMB_Inventory_Manager_Guide.pdf](docs/PMB_Inventory_Manager_Guide.pdf)

**This is what updates the computers.** The PMB computer installs a new version from here at 3:30 am (or with
Settings -> Updates -> Install now), laptops each time they start. The install kits for setting up a new computer
(Setup.exe, .run) are kept separately and are built only when one is needed, so their number can be older than this one:
any kit from v50 on updates itself to the version above.
"""


def main():
    if len(sys.argv) != 2 or not os.path.isdir(sys.argv[1]):
        sys.exit(__doc__)
    dest = sys.argv[1]
    src = open(os.path.join(ROOT, "beer_manager.py"), encoding="utf-8").read()
    version = re.search(r'^APP_VERSION\s*=\s*"([^"]+)"', src, re.M).group(1)
    changelog = open(os.path.join(ROOT, "CHANGELOG.md"), encoding="utf-8").read()
    m = re.search(r"^- \*\*" + re.escape(version) + r"\*\*.*$", changelog, re.M)
    notes = re.sub(r"^v[\d.]+ \([^)]*\):\s*", "", re.sub(r"\*\*|`", "", m.group(0)[2:])) if m else ""
    files = {}
    for rel in FILES:
        if not os.path.exists(os.path.join(ROOT, rel)):   # the user guide is optional
            continue
        data = open(os.path.join(ROOT, rel), "rb").read()
        out = os.path.join(dest, rel)
        os.makedirs(os.path.dirname(out) or dest, exist_ok=True)
        with open(out, "wb") as f:
            f.write(data)
        files[rel] = {"sha256": hashlib.sha256(data).hexdigest(), "size": len(data)}
    today = datetime.date.today().isoformat()
    man = {"version": version, "date": today, "notes": notes, "min_python": "3.9", "files": files}
    with open(os.path.join(dest, "latest.json"), "w", encoding="utf-8") as f:
        json.dump(man, f, indent=2)
        f.write("\n")
    with open(os.path.join(dest, "README.md"), "w", encoding="utf-8") as f:
        f.write(README.format(version=version, date=today))
    print(f"Prepared release {version} in {dest} ({len(files)} files + latest.json). Commit and push it.")


if __name__ == "__main__":
    main()
