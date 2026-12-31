"""Automated checks for Markdown links/anchors and example notebook hygiene."""

from __future__ import annotations

import ast
import json
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
LINK_RE = re.compile(r"\]\(([^)\s]+)\)")


def _github_heading_slug(raw_heading: str) -> str:
    """Compute a GitHub-style Markdown heading slug preserving '--' from removed punctuation."""
    text = re.sub(r"<[^>]+>", "", raw_heading).strip().lower()
    text = re.sub(r"[^\w\s-]", "", text)
    return text.replace(" ", "-")


def _collect_anchors(md_path: Path) -> set[str]:
    content = md_path.read_text(encoding="utf-8")
    anchors = set(re.findall(r'<a\s+id="([^"]+)"', content))
    for line in content.splitlines():
        match = re.match(r"^#{1,6}\s+(.*)$", line)
        if match:
            slug = _github_heading_slug(match.group(1))
            if slug:
                anchors.add(slug)
    return anchors


def test_markdown_links_and_anchors_are_valid() -> None:
    md_files = [REPO_ROOT / "README.md", *sorted((REPO_ROOT / "docs").rglob("*.md"))]
    anchor_cache = {path.resolve(): _collect_anchors(path) for path in md_files}
    broken: list[str] = []

    for md_file in md_files:
        for lineno, line in enumerate(md_file.read_text(encoding="utf-8").splitlines(), 1):
            for match in LINK_RE.finditer(line):
                target = match.group(1)
                if target.startswith(("http://", "https://", "mailto:")):
                    continue
                if "#" in target:
                    path_part, anchor = target.split("#", 1)
                else:
                    path_part, anchor = target, ""
                resolved = (md_file.parent / path_part).resolve() if path_part else md_file.resolve()
                if path_part and not resolved.exists():
                    broken.append(f"{md_file.relative_to(REPO_ROOT)}:{lineno} -> missing file {target}")
                elif anchor and resolved in anchor_cache and anchor not in anchor_cache[resolved]:
                    broken.append(f"{md_file.relative_to(REPO_ROOT)}:{lineno} -> missing anchor {target}")

    assert not broken, "Broken markdown links/anchors:\n" + "\n".join(broken)


def test_example_notebooks_are_clean_and_valid() -> None:
    examples_dir = REPO_ROOT / "examples"
    if not examples_dir.exists():
        return
    issues: list[str] = []
    for nb_path in sorted(examples_dir.rglob("*.ipynb")):
        rel = nb_path.relative_to(REPO_ROOT)
        nb = json.loads(nb_path.read_text(encoding="utf-8"))
        for idx, cell in enumerate(nb.get("cells", [])):
            if cell.get("cell_type") != "code":
                continue
            if cell.get("execution_count") is not None or cell.get("outputs"):
                issues.append(f"{rel}:cell {idx} has non-empty execution_count or outputs")
            src = "".join(cell.get("source", []))
            cleaned = "\n".join(line for line in src.splitlines() if not line.lstrip().startswith(("%", "!")))
            ast.parse(cleaned, filename=f"{rel}#cell-{idx}")

    assert not issues, "Example notebook issues:\n" + "\n".join(issues)
