"""Build a classified Markdown mirror for retrieval, preserving relative links."""

import argparse
import os
import re
import subprocess
from pathlib import Path
from urllib.parse import quote, unquote

ROOT = Path(__file__).resolve().parent
RAG = ROOT / "RAG"


def destination(src):
    rel = src.relative_to(ROOT)
    if rel == Path("AGENTS.md"):
        return RAG / rel
    if rel == Path("docs/quick-cache.md"):
        return RAG / rel.name
    if rel.is_relative_to("reports/methods"):
        return RAG / rel.relative_to("reports")
    if rel.parent == Path("docs"):
        section = {"ndu-json.md": "json", "ndu-report.md": "report",
                   "original-sample-qc.md": "report", "report-layout.md": "report",
                   "platform.md": "platform"}
        return RAG / "docs" / section.get(src.name, "other") / src.name
    return RAG / "guides" / rel


def link(path, parent):
    return quote(Path(os.path.relpath(path, parent)).as_posix())


def documents():
    files = subprocess.check_output(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z", "--", "*.md"],
        cwd=ROOT,
    ).decode("utf-8").split("\0")
    paths = [ROOT / name for name in files if name and not name.startswith("RAG/")]
    # Local development notes and their RAG copies are both ignored by Git.
    paths.extend((ROOT / "devlog").rglob("*.md"))
    return {src: destination(src) for src in paths if src.is_file()}


def render(src, dest, mapping):
    def adjust(match):
        url = match[1]
        if url.startswith(("#", "/")) or ":" in url:
            return match[0]
        path, sep, anchor = url.partition("#")
        target = (src.parent / unquote(path)).resolve()
        return "](" + link(mapping.get(target, target), dest.parent) + sep + anchor + ")"

    return re.sub(r"\]\(([^)]+)\)", adjust, src.read_text(encoding="utf-8-sig"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check copies without writing")
    args = parser.parse_args()
    mapping = documents()
    pages = {}
    index = ["# RAG 문서 색인", "",
             "검색용 사본이다. 편집은 원문에서 하고 저장소 루트에서 `python sync_rag.py`를 실행한다.",
             "동기화 확인 명령은 `python sync_rag.py --check`다. 검색 대상은 이 폴더의 Markdown이다.",
             "", "| 분류 | 검색용 문서 | 원문 |", "|---|---|---|"]
    for src, dest in sorted(mapping.items(), key=lambda pair: pair[1]):
        pages[dest] = render(src, dest, mapping)
        if src.is_relative_to(ROOT / "devlog"):
            continue  # Keep private note names out of the shared index.
        category = dest.parent.relative_to(RAG).as_posix() if dest.parent != RAG else "지침"
        index.append(f"| {category} | [{dest.name}]({link(dest, RAG)}) "
                     f"| [{src.relative_to(ROOT).as_posix()}]({link(src, RAG)}) |")
    pages[RAG / "index.md"] = "\n".join(index) + "\n"
    stale = set(RAG.rglob("*.md")) - pages.keys()
    for path, content in pages.items():
        if path.exists() and path.read_text(encoding="utf-8") == content:
            continue
        if args.check:
            stale.add(path)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
    if stale:
        raise SystemExit("Check RAG files: " + ", ".join(str(p.relative_to(ROOT)) for p in stale))
    print(f"RAG: {len(mapping)} documents and index")


if __name__ == "__main__":
    main()
