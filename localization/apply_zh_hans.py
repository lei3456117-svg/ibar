#!/usr/bin/env python3
"""Apply the standalone zh-Hans pack (localization/zh-Hans.json) to Thaw/Resources/Localizable.xcstrings."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACK_PATH = Path(__file__).resolve().parent / "zh-Hans.json"
XCSTRINGS_PATH = ROOT / "Thaw" / "Resources" / "Localizable.xcstrings"

PLACEHOLDER_RE = re.compile(r"%[0-9$]*(?:@|lld|d|lf)")


def main() -> None:
    with PACK_PATH.open("r", encoding="utf-8") as f:
        pack: dict[str, str] = json.load(f)

    with XCSTRINGS_PATH.open("r", encoding="utf-8") as f:
        xcstrings = json.load(f)

    strings = xcstrings.get("strings", {})
    updated = 0
    for key, value in pack.items():
        if key not in strings:
            continue
        entry = strings[key]
        if entry.get("shouldTranslate") is False:
            continue
        locs = entry.setdefault("localizations", {})
        locs["zh-Hans"] = {
            "stringUnit": {
                "state": "translated",
                "value": value,
            }
        }
        updated += 1

    with XCSTRINGS_PATH.open("w", encoding="utf-8") as f:
        json.dump(xcstrings, f, ensure_ascii=False, indent=2)
        f.write("\n")

    # Verify placeholder counts
    mismatches = []
    for key, entry in strings.items():
        zh = entry.get("localizations", {}).get("zh-Hans", {}).get("stringUnit", {}).get("value", "")
        if not zh:
            continue
        k_specs = PLACEHOLDER_RE.findall(key)
        z_specs = PLACEHOLDER_RE.findall(zh)
        if len(k_specs) != len(z_specs):
            mismatches.append((key, zh, k_specs, z_specs))

    remaining = sum(
        1
        for k, v in strings.items()
        if k != ""
        and v.get("shouldTranslate") is not False
        and re.search(r"[A-Za-z]{2,}", k)
        and not re.search(
            r"[\u4e00-\u9fff]",
            v.get("localizations", {}).get("zh-Hans", {}).get("stringUnit", {}).get("value", ""),
        )
    )

    print(f"Applied {updated} zh-Hans entries.")
    print(f"Remaining English-only translatable entries: {remaining}")
    print(f"Placeholder count mismatches: {len(mismatches)}")
    for m in mismatches[:10]:
        print("  MISMATCH:", m)


if __name__ == "__main__":
    main()
