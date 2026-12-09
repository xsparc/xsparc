"""Generate an offline project finder and check authoritative public-source coverage."""

import argparse
import html
import json
import os
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATEGORIES = (
    "AI & developer tools",
    "Simulation & graphics",
    "Devices & operating systems",
    "Learning & experiments",
    "Profile & navigation",
)
FIELDS = {"repo", "title", "category", "summary", "start", "needs", "limit", "tags"}


def validate(data):
    if not isinstance(data, dict) or set(data) != {
        "schema_version",
        "owner",
        "reviewed_on",
        "projects",
    }:
        raise ValueError("invalid catalog envelope")
    if data["schema_version"] != 1 or data["owner"] != "xsparc":
        raise ValueError("unsupported catalog")
    from datetime import date

    date.fromisoformat(data["reviewed_on"])
    projects = data["projects"]
    if not isinstance(projects, list) or not 1 <= len(projects) <= 200:
        raise ValueError("invalid project count")
    names = set()
    for project in projects:
        if not isinstance(project, dict) or set(project) != FIELDS:
            raise ValueError("invalid project fields")
        for field in FIELDS - {"tags"}:
            value = project[field]
            if (
                not isinstance(value, str)
                or not 1 <= len(value) <= 400
                or any(ord(c) < 32 for c in value)
            ):
                raise ValueError("invalid project text")
        name = project["repo"]
        if not re.fullmatch(r"[A-Za-z0-9_.-]{1,100}", name) or name.casefold() in names:
            raise ValueError("invalid or duplicate repository")
        names.add(name.casefold())
        if project["category"] not in CATEGORIES:
            raise ValueError("unknown category")
        tags = project["tags"]
        if (
            not isinstance(tags, list)
            or not 1 <= len(tags) <= 8
            or any(not isinstance(t, str) or not 1 <= len(t) <= 50 for t in tags)
        ):
            raise ValueError("invalid tags")
    return projects


def generate(data):
    projects = validate(data)
    cards = []
    for project in sorted(projects, key=lambda p: p["title"].casefold()):
        p = {
            key: html.escape(value, quote=True)
            for key, value in project.items()
            if key != "tags"
        }
        tags = " · ".join(html.escape(tag) for tag in project["tags"])
        cards.append(f'''<article data-category="{p["category"]}">
<p class="category">{p["category"]}</p><h2><a href="https://github.com/xsparc/{p["repo"]}#readme">{p["title"]}</a></h2>
<p>{p["summary"]}</p><dl><dt>Start here</dt><dd>{p["start"]}</dd><dt>You will need</dt><dd>{p["needs"]}</dd><dt>Scope</dt><dd>{p["limit"]}</dd></dl>
<p class="tags">{tags}</p><a class="work" href="https://github.com/xsparc/{p["repo"]}/pulls">Review ongoing work →</a></article>''')
    template = (ROOT / "catalog/template.html").read_text(encoding="utf-8")
    options = "".join(
        f"<option>{html.escape(category)}</option>" for category in CATEGORIES
    )
    return (
        template.replace("<!--OPTIONS-->", options)
        .replace("<!--CARDS-->", "\n".join(cards))
        .replace("{{COUNT}}", str(len(projects)))
        .replace("{{DATE}}", data["reviewed_on"])
        .replace("/*FILTER*/", (ROOT / "catalog/filter.js").read_text(encoding="utf-8"))
    )


def compare_inventory(projects, repositories):
    expected = {p["repo"].casefold() for p in projects}
    actual = {
        r["name"].casefold()
        for r in repositories
        if r["owner"]["login"].casefold() == "xsparc"
        and not r["private"]
        and not r["fork"]
        and not r["archived"]
    }
    if expected != actual:
        raise ValueError(
            f"coverage changed: missing={sorted(actual - expected)} extra={sorted(expected - actual)}"
        )


def fetch_inventory():
    repositories = []
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "xsparc-project-catalog",
    }
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    for page in range(1, 11):
        request = urllib.request.Request(
            f"https://api.github.com/users/xsparc/repos?type=owner&per_page=100&page={page}",
            headers=headers,
        )
        with urllib.request.urlopen(request, timeout=30) as response:
            content = response.read(4 * 1024 * 1024 + 1)
        if len(content) > 4 * 1024 * 1024:
            raise ValueError("inventory page too large")
        batch = json.loads(content)
        if not isinstance(batch, list):
            raise TypeError("invalid GitHub response")
        repositories.extend(batch)
        if len(batch) < 100:
            return repositories
    raise ValueError("inventory exceeds pagination bound")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="fail when the committed HTML needs regeneration",
    )
    parser.add_argument(
        "--check-inventory",
        action="store_true",
        help="compare all active public source repos against live GitHub",
    )
    args = parser.parse_args()
    try:
        data = json.loads((ROOT / "catalog/projects.json").read_text(encoding="utf-8"))
        result = generate(data)
        output = ROOT / "catalog/index.html"
        if args.check:
            if output.read_text(encoding="utf-8") != result:
                raise ValueError(
                    "run python scripts/catalog.py to regenerate the catalog"
                )
        else:
            output.write_text(result, encoding="utf-8", newline="\n")
        if args.check_inventory:
            compare_inventory(data["projects"], fetch_inventory())
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Catalog check failed: {error}")
        return 1
    print(
        f"PASS: {len(data['projects'])} projects; generated catalog current"
        + ("; live inventory complete" if args.check_inventory else "")
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
