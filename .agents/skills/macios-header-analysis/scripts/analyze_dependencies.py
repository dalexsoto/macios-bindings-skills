#!/usr/bin/env python3
"""Analyze dependencies between xcframeworks in a directory.

Usage: python3 analyze_dependencies.py <directory-containing-xcframeworks>

Outputs a dependency graph and suggested build order.
"""

import sys
import os
import re
from pathlib import Path
from collections import defaultdict


def find_xcframeworks(directory: str) -> list[Path]:
    """Find all .xcframework directories."""
    path = Path(directory)
    return sorted(path.glob("*.xcframework"))


def get_headers_dir(xcframework: Path) -> Path | None:
    """Get the Headers directory from the first iOS slice."""
    for subdir in sorted(xcframework.iterdir()):
        if subdir.is_dir() and "ios-arm64" in subdir.name and "simulator" not in subdir.name:
            framework_name = xcframework.stem
            headers = subdir / f"{framework_name}.framework" / "Headers"
            if headers.exists():
                return headers
    # Fallback to any slice
    for subdir in sorted(xcframework.iterdir()):
        if subdir.is_dir() and not subdir.name.startswith("."):
            framework_name = xcframework.stem
            headers = subdir / f"{framework_name}.framework" / "Headers"
            if headers.exists():
                return headers
    return None


def extract_imports(headers_dir: Path, all_framework_names: set[str]) -> set[str]:
    """Extract imports of other SDK frameworks from headers."""
    deps = set()
    for header in headers_dir.glob("*.h"):
        content = header.read_text(errors="ignore")
        # Match: #import <FrameworkName/Header.h> or @import FrameworkName;
        for match in re.finditer(r'#import\s*<(\w+)/', content):
            imported = match.group(1)
            if imported in all_framework_names:
                deps.add(imported)
        for match in re.finditer(r'@import\s+(\w+)\s*;', content):
            imported = match.group(1)
            if imported in all_framework_names:
                deps.add(imported)
        # Also check for forward declarations of SDK types
        # (less reliable, but catches some cases)
    return deps


def topological_sort(graph: dict[str, set[str]]) -> list[str]:
    """Topological sort of dependency graph. Returns build order."""
    in_degree = defaultdict(int)
    all_nodes = set(graph.keys())
    for deps in graph.values():
        all_nodes.update(deps)

    for node in all_nodes:
        if node not in in_degree:
            in_degree[node] = 0

    for node, deps in graph.items():
        for dep in deps:
            in_degree[node] += 1  # node depends on dep

    # Start with nodes that have no dependencies
    queue = [n for n in sorted(all_nodes) if in_degree[n] == 0 or n not in graph]
    result = []
    visited = set()

    while queue:
        node = queue.pop(0)
        if node in visited:
            continue
        visited.add(node)
        result.append(node)

        # Find nodes whose dependencies are now satisfied
        for candidate, deps in graph.items():
            if candidate in visited:
                continue
            if all(d in visited for d in deps):
                if candidate not in queue:
                    queue.append(candidate)
        queue.sort()

    # Add any remaining (circular deps)
    for node in sorted(all_nodes):
        if node not in visited:
            result.append(node)

    return result


def analyze_framework_api(headers_dir: Path, framework_name: str) -> dict:
    """Quick API surface analysis of a framework's headers."""
    stats = {
        "classes": [],
        "protocols": [],
        "enums": [],
        "constants": [],
        "blocks": [],
        "has_swift": False,
        "header_count": 0,
    }

    for header in sorted(headers_dir.glob("*.h")):
        stats["header_count"] += 1
        if header.name.endswith("-Swift.h"):
            stats["has_swift"] = True

        content = header.read_text(errors="ignore")

        # Classes
        for match in re.finditer(r'@interface\s+(\w+)\s*(?::\s*(\w+))?', content):
            cls_name = match.group(1)
            base = match.group(2) or "NSObject"
            if cls_name not in [c["name"] for c in stats["classes"]]:
                stats["classes"].append({"name": cls_name, "base": base})

        # Protocols
        for match in re.finditer(r'@protocol\s+(\w+)\s*(?:<|$)', content, re.MULTILINE):
            proto_name = match.group(1)
            if proto_name not in stats["protocols"]:
                stats["protocols"].append(proto_name)

        # Enums
        for match in re.finditer(r'typedef\s+NS_(?:ENUM|OPTIONS|CLOSED_ENUM)\s*\(\s*\w+\s*,\s*(\w+)\s*\)', content):
            enum_name = match.group(1)
            if enum_name not in stats["enums"]:
                stats["enums"].append(enum_name)

        # Constants
        for match in re.finditer(r'(?:FOUNDATION_EXPORT|extern)\s+.*?(\w+)\s*;', content):
            const_name = match.group(1)
            if const_name not in stats["constants"]:
                stats["constants"].append(const_name)

        # Block typedefs
        for match in re.finditer(r'typedef\s+\w+\s*\(\s*\^\s*(\w+)\s*\)', content):
            block_name = match.group(1)
            if block_name not in stats["blocks"]:
                stats["blocks"].append(block_name)

    return stats


def main():
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <directory-containing-xcframeworks>", file=sys.stderr)
        sys.exit(1)

    directory = sys.argv[1]
    xcframeworks = find_xcframeworks(directory)

    if not xcframeworks:
        print(f"No .xcframework directories found in {directory}", file=sys.stderr)
        sys.exit(1)

    print(f"Found {len(xcframeworks)} xcframeworks:\n")

    # Collect all framework names
    all_names = {xc.stem for xc in xcframeworks}

    # Build dependency graph and API stats
    graph = {}
    api_stats = {}

    for xc in xcframeworks:
        name = xc.stem
        headers_dir = get_headers_dir(xc)

        if headers_dir:
            deps = extract_imports(headers_dir, all_names - {name})
            graph[name] = deps
            api_stats[name] = analyze_framework_api(headers_dir, name)
        else:
            graph[name] = set()
            api_stats[name] = {"classes": [], "protocols": [], "enums": [],
                              "constants": [], "blocks": [], "has_swift": False, "header_count": 0}

    # Print per-framework info
    for name in sorted(graph.keys()):
        stats = api_stats[name]
        deps = graph[name]
        swift_marker = " [Swift]" if stats["has_swift"] else " [ObjC]"
        print(f"📦 {name}{swift_marker}")
        print(f"   Headers: {stats['header_count']}")
        print(f"   Classes: {len(stats['classes'])}")
        print(f"   Protocols: {len(stats['protocols'])}")
        print(f"   Enums: {len(stats['enums'])}")
        print(f"   Constants: {len(stats['constants'])}")
        print(f"   Block types: {len(stats['blocks'])}")
        if deps:
            print(f"   Depends on: {', '.join(sorted(deps))}")
        else:
            print(f"   Depends on: (none — leaf framework)")
        print()

    # Compute build order
    build_order = topological_sort(graph)

    print("=" * 60)
    print("Suggested build order:")
    for i, name in enumerate(build_order, 1):
        deps = graph.get(name, set())
        dep_str = f" (after: {', '.join(sorted(deps))})" if deps else " (independent)"
        print(f"  {i}. {name}{dep_str}")

    print()
    print("Dependency graph (→ means 'depends on'):")
    for name in build_order:
        deps = graph.get(name, set())
        if deps:
            for dep in sorted(deps):
                print(f"  {name} → {dep}")
        else:
            print(f"  {name} (root)")


if __name__ == "__main__":
    main()
