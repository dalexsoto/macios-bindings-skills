#!/usr/bin/env python3
"""Analyze an xcframework to extract metadata for binding project creation.

Usage: python3 analyze_xcframework.py <path-to-xcframework>

Outputs framework metadata: platforms, architectures, headers, module info.
"""

import sys
import os
import plistlib
import json
from pathlib import Path


def analyze_xcframework(xcframework_path: str) -> dict:
    path = Path(xcframework_path)
    if not path.exists():
        print(f"Error: {xcframework_path} does not exist", file=sys.stderr)
        sys.exit(1)

    if not path.suffix == '.xcframework':
        print(f"Error: {xcframework_path} is not an xcframework", file=sys.stderr)
        sys.exit(1)

    framework_name = path.stem
    result = {
        "name": framework_name,
        "path": str(path.resolve()),
        "libraries": [],
        "headers": [],
        "has_swift": False,
        "has_objc": False,
        "module_map": None,
    }

    # Parse Info.plist
    info_plist = path / "Info.plist"
    if info_plist.exists():
        with open(info_plist, 'rb') as f:
            plist = plistlib.load(f)

        for lib in plist.get("AvailableLibraries", []):
            lib_info = {
                "identifier": lib.get("LibraryIdentifier", ""),
                "platform": lib.get("SupportedPlatform", ""),
                "platform_variant": lib.get("SupportedPlatformVariant", ""),
                "architectures": lib.get("SupportedArchitectures", []),
                "library_path": lib.get("LibraryPath", ""),
                "binary_path": lib.get("BinaryPath", ""),
            }
            result["libraries"].append(lib_info)

    # Find headers from the first available library
    for lib in result["libraries"]:
        lib_dir = path / lib["identifier"] / lib["library_path"]
        headers_dir = lib_dir / "Headers"
        if headers_dir.exists():
            headers = sorted([
                h.name for h in headers_dir.iterdir()
                if h.suffix == '.h' and not h.name.startswith('.')
            ])
            result["headers"] = headers

            # Check for Swift-generated header
            swift_header = lib_dir / "Headers" / f"{framework_name}-Swift.h"
            if swift_header.exists():
                result["has_swift"] = True

            # Check for ObjC headers (non-Swift)
            objc_headers = [h for h in headers if not h.endswith('-Swift.h')]
            if objc_headers:
                result["has_objc"] = True
            break

    # Check for module map
    for lib in result["libraries"]:
        lib_dir = path / lib["identifier"] / lib["library_path"]
        modules_dir = lib_dir / "Modules"
        modulemap = modules_dir / "module.modulemap"
        if modulemap.exists():
            result["module_map"] = modulemap.read_text()

        # Check for swift module
        swift_module = modules_dir / f"{framework_name}.swiftmodule"
        if swift_module.exists():
            result["has_swift"] = True
        break

    return result


def print_report(info: dict):
    print(f"Framework: {info['name']}")
    print(f"Path: {info['path']}")
    print(f"Has Objective-C: {info['has_objc']}")
    print(f"Has Swift: {info['has_swift']}")
    print()

    print("Supported Platforms:")
    for lib in info["libraries"]:
        variant = f" ({lib['platform_variant']})" if lib['platform_variant'] else ""
        archs = ", ".join(lib['architectures'])
        print(f"  - {lib['platform']}{variant}: {archs}")
    print()

    print(f"Headers ({len(info['headers'])}):")
    # Show first 20 headers, with note if truncated
    display_headers = info['headers'][:20]
    for h in display_headers:
        print(f"  - {h}")
    if len(info['headers']) > 20:
        print(f"  ... and {len(info['headers']) - 20} more")
    print()

    if info['module_map']:
        print("Module Map:")
        for line in info['module_map'].strip().split('\n'):
            print(f"  {line}")


def main():
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <path-to-xcframework>", file=sys.stderr)
        sys.exit(1)

    info = analyze_xcframework(sys.argv[1])
    print_report(info)

    # Also output JSON for programmatic use
    json_path = Path(sys.argv[1]).stem + "_analysis.json"
    with open(json_path, 'w') as f:
        json.dump(info, f, indent=2)
    print(f"\nJSON output saved to: {json_path}")


if __name__ == "__main__":
    main()
