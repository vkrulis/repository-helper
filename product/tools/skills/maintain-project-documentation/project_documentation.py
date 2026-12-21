#!/usr/bin/env python3
"""Read-only validation and inventory for Flexideo project documentation."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

CURATED_AREAS = ("aplikace", "datovy-model", "integrace", "uzivatelska-prirucka", "zadavaci-dokumentace")
PRIVATE_AREAS = {"_meta", "agent-context", "internal", "project", "missions"}
CANONICAL_AREAS = PRIVATE_AREAS - {"project", "missions"} | set(CURATED_AREAS) | {"assets", "reference"}
ATTACHMENT_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".pdf"}
REFERENCE_FAMILIES = {
    "fdt": "implemented",
    "tables": "producer-contract-required",
    "actions": "producer-contract-required",
    "processes": "producer-contract-required",
    "pages": "producer-contract-required",
    "application": "proposal",
    "comex": "proposal",
    "usage": "proposal",
    "indexes": "proposal",
}
ANALYTICAL_NAMES = {
    "epics", "visions", "evidence", "decisions", "questions",
    "sessions", "checkpoints", "analysis", "baseline",
}
FDT_REQUIRED = (
    "manifest.json",
    "index.md",
    "fdt/index.md",
    "indexes/fdt/segments.jsonl",
    "indexes/fdt/by-xds-id.json",
)
DOCUMENT_CLASSES = {"data", "view", "pseudo"}
PROVENANCE_HEADING = "## Zdroje a aktuálnost"


def is_project_memory(root: Path) -> bool:
    return (root / ".project-memory/schema-version").is_file()


def read_memory_version(root: Path) -> str | None:
    marker = root / ".project-memory/schema-version"
    if not marker.is_file():
        return None
    return marker.read_text(encoding="utf-8", errors="replace").strip()


def safe_relative(value: str) -> bool:
    path = Path(value)
    return bool(value) and not path.is_absolute() and ".." not in path.parts


def validate_fdt_reference(root: Path, errors: list[str], warnings: list[str]) -> dict:
    reference = root / "docs/reference"
    fdt_root = reference if (reference / "manifest.json").is_file() else reference / "fdt"
    info = {"present": fdt_root.is_dir(), "documents": 0, "classes": {}}
    if not fdt_root.exists():
        return info
    if not fdt_root.is_dir():
        errors.append("docs/reference/fdt must be a directory")
        return info

    for relative in FDT_REQUIRED:
        if not (fdt_root / relative).is_file():
            errors.append(f"FDT reference is missing {relative}")

    manifest = fdt_root / "manifest.json"
    manifest_data = None
    if manifest.is_file():
        try:
            manifest_data = json.loads(manifest.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"Invalid FDT manifest.json: {exc}")
        if isinstance(manifest_data, dict):
            owned = manifest_data.get("owned_files")
            if owned is not None:
                if not isinstance(owned, list):
                    errors.append("FDT manifest owned_files must be a list when present")
                else:
                    for value in owned:
                        if not isinstance(value, str) or not safe_relative(value):
                            errors.append(f"Unsafe FDT owned_files entry: {value!r}")
                            continue
                        if not (fdt_root / value).is_file():
                            errors.append(f"FDT manifest-owned file is missing: {value}")

    fdt_dir = fdt_root / "fdt"
    if fdt_dir.is_dir():
        info["documents"] = len([p for p in fdt_dir.glob("*.md") if p.name != "index.md"])

    documents_index = fdt_root / "indexes/fdt/documents.jsonl"
    if documents_index.is_file():
        classes: dict[str, int] = {}
        for number, raw in enumerate(documents_index.read_text(encoding="utf-8").splitlines(), 1):
            if not raw.strip():
                continue
            try:
                item = json.loads(raw)
            except json.JSONDecodeError as exc:
                errors.append(f"documents.jsonl line {number}: {exc}")
                continue
            if not isinstance(item, dict):
                errors.append(f"documents.jsonl line {number}: object expected")
                continue
            kind = item.get("document_class")
            if kind not in DOCUMENT_CLASSES:
                errors.append(
                    f"documents.jsonl line {number}: document_class must be data/view/pseudo"
                )
                continue
            classes[kind] = classes.get(kind, 0) + 1
            name = item.get("name")
            if not isinstance(name, str) or not name.strip():
                errors.append(f"documents.jsonl line {number}: missing document name")
        info["classes"] = classes
    else:
        warnings.append(
            "FDT reference has no indexes/fdt/documents.jsonl; data/view/pseudo "
            "classification must come from the producer or verified XDS analysis."
        )
    return info


def validate_proposed_reference_families(
    root: Path, warnings: list[str]
) -> dict[str, dict]:
    reference_root = root / "docs/reference"
    result: dict[str, dict] = {}
    for family, status in REFERENCE_FAMILIES.items():
        path = reference_root / family
        present = path.is_dir()
        entry = {
            "present": present,
            "status": status,
            "markdown_files": len(list(path.rglob("*.md"))) if present else 0,
            "json_files": len(list(path.rglob("*.json"))) if present else 0,
            "jsonl_files": len(list(path.rglob("*.jsonl"))) if present else 0,
        }
        result[family] = entry
        if not present or family == "fdt":
            continue
        warnings.append(
            f"docs/reference/{family}/ is a proposal-stage generated reference family; "
            "do not treat it as canonical without an accepted producer/packager/manifest contract."
        )
        if family in {"application", "comex", "usage"} and not (path / "index.md").is_file():
            warnings.append(f"docs/reference/{family}/ exists but index.md is missing")
    return result


def validate_curated_pages(root: Path, warnings: list[str]) -> dict[str, dict]:
    docs = root / "docs"
    result: dict[str, dict] = {}
    for area in CURATED_AREAS:
        area_root = docs / area
        files = list(area_root.rglob("*.md")) if area_root.is_dir() else []
        missing_provenance: list[str] = []
        for page in files:
            if page.name.lower() in {"index.md", "readme.md"}:
                continue
            text = page.read_text(encoding="utf-8", errors="replace")
            if PROVENANCE_HEADING not in text:
                missing_provenance.append(page.relative_to(root).as_posix())
        if missing_provenance:
            for rel in missing_provenance:
                warnings.append(
                    f"{rel} has no '{PROVENANCE_HEADING}' section; current-state claims "
                    "should expose scope, source, verification date and limitations."
                )
        result[area] = {
            "present": area_root.is_dir(),
            "markdown_files": len(files),
            "missing_provenance": missing_provenance,
        }
    return result


def validate(root: Path) -> tuple[list[str], list[str], dict]:
    errors: list[str] = []
    warnings: list[str] = []
    root = root.resolve()
    docs = root / "docs"
    memory = is_project_memory(root)
    version = read_memory_version(root)

    if memory and (docs / "project").exists():
        errors.append("Project Memory must not contain helper-native docs/project; analytical scope belongs to project/epics/.")

    if docs.exists() and not docs.is_dir():
        errors.append("docs must be a directory")
    elif docs.is_dir():
        if not (docs / "index.md").is_file():
            warnings.append("docs/ exists but docs/index.md is missing")
        for name in sorted(ANALYTICAL_NAMES):
            path = docs / name
            if path.exists():
                warnings.append(
                    f"docs/{name}/ looks analytical; verify that it does not duplicate Project Memory."
                )

    curated = validate_curated_pages(root, warnings)
    fdt = validate_fdt_reference(root, errors, warnings)
    references = validate_proposed_reference_families(root, warnings)
    publication = validate_publication(root, errors, warnings)

    report = {
        "project_memory": memory,
        "memory_version": version,
        "docs_present": docs.is_dir(),
        "curated_areas": curated,
        "reference_families": references,
        "fdt_reference": fdt,
        "publication": publication,
        "standard_roots": sorted(CANONICAL_AREAS),
    }
    return errors, warnings, report


def validate_publication(root: Path, errors: list[str], warnings: list[str]) -> dict:
    """Check privacy and attachment boundaries without publishing or modifying files."""
    docs = root / "docs"
    manifest = docs / "_meta/publication.json"
    if not manifest.is_file():
        return {"present": False, "sections": []}
    try:
        policy = json.loads(manifest.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        errors.append(f"Invalid publication.json: {exc}")
        return {"present": True, "sections": []}
    sections = policy.get("sections") if isinstance(policy, dict) else None
    if not isinstance(policy, dict) or policy.get("contract") != "flexideo-project-documentation-publication/1" or not isinstance(sections, list) or not sections or not all(isinstance(s, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", s) for s in sections):
        errors.append("Invalid explicit documentation publication contract/sections")
        return {"present": True, "sections": []}
    if len(set(s.lower() for s in sections)) != len(sections) or any(s in {".", "..", "index"} for s in sections):
        errors.append("Duplicate or unsafe documentation publication section")
    for section in sections:
        if section.lower().removesuffix(".md") in PRIVATE_AREAS:
            errors.append(f"Private docs section must not be published: {section}")
        elif section not in CANONICAL_AREAS:
            warnings.append(f"Legacy documentation section requires reviewed migration: {section}")
    assets = docs / "assets"
    for page in assets.rglob("*.md") if assets.exists() else ():
        warnings.append(f"{page.relative_to(root).as_posix()} is attachment context only; it must not become a web page or sidebar category")
    for name in ("reference", "references"):
        producer = docs / name / "manifest.json"
        if producer.is_file():
            try:
                data = json.loads(producer.read_text(encoding="utf-8-sig"))
                digests = data.get("sha256", {})
                if not isinstance(digests, dict):
                    raise ValueError("producer sha256 must be an object")
                if name in sections and not digests and any(producer.parent.rglob("*.md")):
                    errors.append(f"Published generated reference requires producer SHA-256 metadata: docs/{name}")
                for relative, expected in digests.items():
                    if not safe_relative(relative):
                        raise ValueError("unsafe producer-owned path")
                    file = producer.parent / relative
                    if not file.resolve().is_relative_to(producer.parent.resolve()) or file.is_symlink() or not file.is_file() or hashlib.sha256(file.read_bytes()).hexdigest() != expected:
                        errors.append(f"Generated reference differs from producer: docs/{name}/{relative}")
            except (OSError, ValueError, TypeError) as exc:
                errors.append(f"Invalid producer manifest docs/{name}/manifest.json: {exc}")
    return {"present": True, "sections": sections, "assets_navigation": False}


def inventory(root: Path) -> dict:
    errors, warnings, report = validate(root.resolve())
    report["errors"] = errors
    report["warnings"] = warnings
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    p_validate = commands.add_parser("validate", help="Validate project documentation boundaries")
    p_validate.add_argument("repository", nargs="?", default=".")

    p_inventory = commands.add_parser("inventory", help="Inventory current project documentation")
    p_inventory.add_argument("repository", nargs="?", default=".")
    p_inventory.add_argument("--json", action="store_true", dest="as_json")

    args = parser.parse_args()
    root = Path(args.repository)

    if args.command == "validate":
        errors, warnings, report = validate(root)
        for item in errors:
            print(f"ERROR: {item}")
        for item in warnings:
            print(f"WARN:  {item}")
        mode = report["memory_version"] or "helper-native/other"
        if errors:
            print(f"FAIL: {len(errors)} error(s), {len(warnings)} warning(s); layout={mode}")
            return 1
        print(f"PASS: project documentation boundary; {len(warnings)} warning(s); layout={mode}")
        return 0

    report = inventory(root)
    if args.as_json:
        print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    else:
        print(f"Project Memory: {report['project_memory']} ({report['memory_version'] or '-'})")
        print(f"docs/: {report['docs_present']}")
        print("Curated areas:")
        for name, area in report["curated_areas"].items():
            print(
                f"  {name:14} present={area['present']} markdown={area['markdown_files']} "
                f"missing-provenance={len(area['missing_provenance'])}"
            )
        print("Reference families:")
        for name, family in report["reference_families"].items():
            print(
                f"  {name:14} status={family['status']} present={family['present']} "
                f"md={family['markdown_files']} json={family['json_files']} "
                f"jsonl={family['jsonl_files']}"
            )
        fdt = report["fdt_reference"]
        print(
            "FDT reference: "
            f"present={fdt['present']} documents={fdt['documents']} classes={fdt['classes']}"
        )
        for item in report["errors"]:
            print(f"ERROR: {item}")
        for item in report["warnings"]:
            print(f"WARN:  {item}")
    return 1 if report["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
