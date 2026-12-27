"""Build one version of the resume from Joe_Wiegert_CV.yaml.

    uv run build.py general
    uv run build.py political

In the YAML, a line with no label goes in both versions. A line labeled
"general:" or "political:" goes only in that version.
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

from ruamel.yaml import YAML
from ruamel.yaml.error import YAMLError

VERSIONS = ("general", "political")
REPO = Path(__file__).resolve().parent
SOURCE = REPO / "Joe_Wiegert_CV.yaml"
CAREER_DIR = Path.home() / "Career" / "resume"
PDF_NAME = "joe-wiegert-resume.pdf"

LEAVE_OUT = object()


def pick(node, version):
    """Return node with only the content that belongs in this version."""
    if isinstance(node, dict):
        if node and set(node) <= set(VERSIONS):
            return pick(node[version], version) if version in node else LEAVE_OUT
        if set(node) & set(VERSIONS):
            sys.exit(f"Labels are mixed with other fields: {', '.join(map(str, node))}")
        picked = {key: pick(value, version) for key, value in node.items()}
        return {key: value for key, value in picked.items() if value is not LEAVE_OUT}
    if isinstance(node, list):
        picked = [pick(item, version) for item in node]
        return [item for item in picked if item is not LEAVE_OUT]
    return node


def load_version(source, version):
    """Read the YAML and return the resume data for one version."""
    data = pick(YAML(typ="safe").load(source.read_text(encoding="utf-8")), version)
    order = data.pop("section_order")
    sections = data["cv"]["sections"]
    if sorted(order) != sorted(sections):
        sys.exit(
            f"section_order for {version} lists {', '.join(order)}, "
            f"but the sections are {', '.join(sections)}."
        )
    data["cv"]["sections"] = {name: sections[name] for name in order}
    return data


def render(data, version):
    """Run RenderCV and return the path of the finished PDF."""
    work_dir = REPO / "rendercv_output" / version
    shutil.rmtree(work_dir, ignore_errors=True)
    work_dir.mkdir(parents=True)
    resolved = work_dir / "resume.yaml"
    writer = YAML()
    writer.sort_base_mapping_type_on_output = False
    with resolved.open("w", encoding="utf-8") as file:
        writer.dump(data, file)

    pdf = work_dir / PDF_NAME
    result = subprocess.run(
        [
            sys.executable, "-m", "rendercv", "render", str(resolved),
            "--pdf-path", str(pdf), "--dont-generate-png",
        ],
        cwd=work_dir,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0 or not pdf.exists():
        print(result.stdout + result.stderr, file=sys.stderr)
        sys.exit(f"The {version} resume was not built. Any earlier PDF is unchanged.")
    return pdf


def git(*args):
    """Run a git command in the repo. Return its output, or None if it failed."""
    try:
        result = subprocess.run(
            ["git", "-C", str(REPO), *args], capture_output=True, text=True, timeout=15
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    return result.stdout.strip() if result.returncode == 0 else None


def check_github():
    """Say whether this copy of the resume matches GitHub. Changes nothing."""
    notes = []
    if git("fetch", "--quiet", "origin", "main") is None:
        notes.append("Could not reach GitHub, so this check may be out of date.")
    if git("status", "--porcelain"):
        notes.append("You have edits that are not committed yet.")
    counts = git("rev-list", "--left-right", "--count", "origin/main...HEAD")
    if counts is None:
        notes.append("Could not compare this copy with GitHub.")
    else:
        behind, ahead = map(int, counts.split())
        if ahead:
            notes.append(f"Commits not pushed to GitHub: {ahead}.")
        if behind:
            notes.append(f"GitHub has commits this Mac does not: {behind}. Run git pull.")
    if notes:
        print("GitHub check:")
        for note in notes:
            print(f"  - {note}")
    else:
        print("GitHub check: up to date.")


def main():
    parser = argparse.ArgumentParser(description="Build one version of the resume.")
    parser.add_argument("version", choices=VERSIONS)
    parser.add_argument(
        "--output",
        type=Path,
        help="save the PDF here, and skip the GitHub check and opening the PDF",
    )
    args = parser.parse_args()

    try:
        data = load_version(SOURCE, args.version)
    except YAMLError as error:
        sys.exit(f"{SOURCE.name} has a formatting mistake:\n{error}")
    pdf = render(data, args.version)

    target = args.output or CAREER_DIR / args.version / PDF_NAME
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(pdf, target)
    print(f"Saved the {args.version} resume: {target}")

    if args.output is None:
        check_github()
        subprocess.run(["open", str(target)], check=False)


if __name__ == "__main__":
    main()
