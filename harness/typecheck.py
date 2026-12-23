#!/usr/bin/env python3
"""
Lightweight source checks for Hack (.hack) files.
Checks Axon namespaces and explicit return annotations on recognized declarations.
"""

import re
import sys
from pathlib import Path


def check_hack_file(path: Path) -> list[str]:
    errors = []
    try:
        content = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        return [f"{path.name}: Could not read Hack source: {exc}"]
    lines = content.splitlines()

    # 1. Namespace validation
    has_namespace = any(
        re.match(r"^\s*namespace\s+Axon\\", line) for line in lines
    )
    if not has_namespace:
        errors.append(f"{path.name}: Missing 'namespace Axon\\...' declaration")

    # 2. Check that functions have explicit return types
    func_pattern = re.compile(
        r"^\s*(public|protected|private)?\s*(static)?\s*(async)?\s*function\s+([A-Za-z0-9_]+)\s*\((.*?)\)\s*([^{;]*)"
    )
    for idx, line in enumerate(lines, start=1):
        match = func_pattern.match(line)
        if match:
            visibility, is_static, is_async, name, params, ret_type = (
                match.groups()
            )
            ret_type = ret_type.strip()
            # Constructors and destructors do not have return types
            if name not in ("__construct", "__destruct"):
                if not ret_type.startswith(":"):
                    # Only a colon that starts the continuation can introduce a return type.
                    if not ret_type:
                        for continuation in lines[idx:]:
                            continuation = continuation.strip()
                            if continuation and not continuation.startswith("//"):
                                ret_type = continuation
                                break
                    if not ret_type.startswith(":"):
                        errors.append(
                            f"{path.name}:{idx}: Method '{name}' is missing an explicit return type annotation"
                        )

    return errors


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    src_dir = root / "src"
    tests_dir = root / "tests"

    all_errors = []
    files_checked = 0

    for directory in (src_dir, tests_dir):
        for path in directory.rglob("*.hack"):
            files_checked += 1
            errs = check_hack_file(path)
            all_errors.extend(errs)

    if not files_checked:
        print("No Hack source files found in src/ or tests/.", file=sys.stderr)
        return 1

    print(
        f"Axon Hack source checker: Analyzed {files_checked} Hack source files."
    )
    if all_errors:
        print(f"FAILED: Found {len(all_errors)} typecheck errors:")
        for err in all_errors:
            print(f"  - {err}")
        return 1

    print("SUCCESS: Hack source checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
