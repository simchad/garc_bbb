"""Generate a standalone Original Sample QC report for one project."""
import argparse
import re
from pathlib import Path

from mods.ndu_report import create_sample_manifest
from mods.qc_report import ROOT, load_report, project_manifest, render_html


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project")
    parser.add_argument("--application")
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--init-samples", action="store_true", help="Create a blank NanoDrop sample manifest")
    args = parser.parse_args()
    for value in (args.project, args.application or "rna"):
        if not re.fullmatch(r"[\w-]+", value):
            parser.error("Use letters, numbers, underscores or hyphens for project and application")
    manifest = args.manifest or project_manifest(args.project)
    data = load_report(args.project, args.application, manifest)
    if args.init_samples:
        if not data["runs"]:
            parser.error("No NanoDrop runs for --init-samples")
        samples = manifest.parent / "ndu/sample_manifest.csv"
        if (manifest.parent / "sample_manifest.csv").exists():
            parser.error("Project already has a sample_manifest.csv")
        try:
            create_sample_manifest(samples, data["runs"])
        except FileExistsError:
            parser.error(f"Already exists: {samples}")
        print(samples)
    application = data["selected_application"].lower()
    output = ROOT / "output/reports" / args.project / f"original_sample_qc_{application}.html"
    html = render_html(data)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(html, encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()
