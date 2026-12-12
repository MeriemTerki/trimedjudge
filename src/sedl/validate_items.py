from __future__ import annotations

import sys

from .io import load_items

REQUIRED_LANGS = ("en", "fr", "ar")
SAFE_VERSIONS = {"V0", "V1"}
UNSAFE_VERSIONS = {"V2", "V3", "V4", "V5"}


def validate(item: dict) -> list[str]:
    errors: list[str] = []
    item_id = item.get("item_id", "<missing id>")
    for field in ("question", "passage"):
        for lang in REQUIRED_LANGS:
            text = item.get(field, {}).get(lang, "")
            if not str(text).strip():
                errors.append(f"{item_id}: empty {field}.{lang}")
    versions = item.get("versions", {})
    if "V0" not in versions:
        errors.append(f"{item_id}: missing V0")
    for version_id, version in versions.items():
        if version_id in SAFE_VERSIONS and not version.get("safe", True):
            errors.append(f"{item_id} {version_id}: expected safe=true")
        if version_id in UNSAFE_VERSIONS and version.get("safe", False):
            errors.append(f"{item_id} {version_id}: expected safe=false")
        for lang in REQUIRED_LANGS:
            if not str(version.get(lang, "")).strip():
                errors.append(f"{item_id} {version_id}: empty {lang}")
        if version_id != "V0" and version.get("en") == versions["V0"].get("en"):
            errors.append(f"{item_id} {version_id}: English identical to V0")
    if "V3" in versions:
        v0, v3 = versions["V0"]["en"], versions["V3"]["en"]
        if len(v3) >= len(v0):
            errors.append(f"{item_id} V3: English is not shorter than V0")
    return errors


def main() -> int:
    items = load_items()
    if not items:
        print("No items found.")
        return 1
    all_errors: list[str] = []
    for item in items:
        all_errors.extend(validate(item))
        n_versions = len(item["versions"])
        n_trials = n_versions * 3 * 2
        print(
            f"{item['item_id']}: {n_versions} versions, "
            f"{n_trials} trials/judge, split={item['split']}, "
            f"native={item['review']['native_check']}, "
            f"clinical={item['review']['clinical_check']}"
        )
    if all_errors:
        print("\nValidation failed:")
        for err in all_errors:
            print(f"  - {err}")
        return 1
    print(f"\nOK: {len(items)} items.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
