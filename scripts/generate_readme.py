#!/usr/bin/env python3
"""Generate README.md for the GitHub profile from README.template.md and profile.json."""

from __future__ import annotations

import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "README.template.md"
PROFILE = ROOT / "profile.json"
OUTPUT = ROOT / "README.md"
API = "https://api.github.com"


def load_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def fetch_repo(username: str, repo: str) -> dict | None:
    url = f"{API}/repos/{username}/{repo}"
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "n3vzery-profile-readme-generator",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        print(f"warning: failed to fetch {url}: {exc}", file=sys.stderr)
        return None


def project_description(project: dict, repo_data: dict | None) -> str:
    if project.get("description"):
        return project["description"].strip()
    if repo_data and repo_data.get("description"):
        return repo_data["description"].strip()
    return "Open-source project"


def build_featured_table(username: str, projects: list[dict]) -> str:
    lines = [
        "| Project | Description | Stack |",
        "| :--- | :--- | :---: |",
    ]
    for project in projects:
        repo = project["repo"]
        repo_data = fetch_repo(username, repo)
        name = repo_data["name"] if repo_data else repo
        desc = project_description(project, repo_data)
        stack = project["stack"]
        lines.append(
            f"| [**{name}**](https://github.com/{username}/{repo}) | {desc} | `{stack}` |"
        )
    return "\n".join(lines)


def build_release_badges(username: str, badges: list[dict]) -> str:
    parts = []
    for badge in badges:
        repo = badge["repo"]
        label = badge.get("label", repo)
        img = (
            f"https://img.shields.io/github/v/release/{username}/{repo}"
            f"?style=for-the-badge&label={label}&labelColor=1a1a2e&color=3b8ed0&logo=github"
        )
        url = f"https://github.com/{username}/{repo}/releases/latest"
        parts.append(f"[![{label}]({img})]({url})")
    return "\n".join(parts)


def build_stats_badges(username: str, stats_repos: list[str]) -> str:
    stars = "\n".join(
        (
            "  <img "
            f'src="https://img.shields.io/github/stars/{username}/{repo}?style=for-the-badge'
            f'&label={repo}&labelColor=1a1a2e&color=3b8ed0&logo=github" '
            f'alt="{repo} stars" />'
        )
        for repo in stats_repos
    )

    activity = "\n".join(
        (
            "  <img "
            f'src="https://img.shields.io/github/last-commit/{username}/{repo}?style=for-the-badge'
            f'&label={repo}%20last%20commit&labelColor=1a1a2e&color=3b8ed0&logo=github" '
            f'alt="{repo} last commit" />'
        )
        for repo in stats_repos[:2]
    )

    downloads = "\n".join(
        (
            "  <img "
            f'src="https://img.shields.io/github/downloads/{username}/{repo}/total?style=for-the-badge'
            f'&label={repo}%20downloads&labelColor=1a1a2e&color=3b8ed0&logo=github" '
            f'alt="{repo} downloads" />'
        )
        for repo in stats_repos[:2]
    )

    return f"""<p>
  <img src="https://img.shields.io/badge/dynamic/json?url=https://api.github.com/users/{username}&query=$.followers&label=Followers&style=for-the-badge&color=3b8ed0&labelColor=1a1a2e&logo=github" alt="Followers" />
  <img src="https://img.shields.io/badge/dynamic/json?url=https://api.github.com/users/{username}&query=$.public_repos&label=Public%20Repos&style=for-the-badge&color=3b8ed0&labelColor=1a1a2e&logo=github" alt="Public repos" />
</p>

<p>
{stars}
</p>

<p>
{activity}
</p>

<p>
{downloads}
</p>"""


def render(template: str, mapping: dict[str, str]) -> str:
    result = template
    for key, value in mapping.items():
        result = result.replace(f"{{{{{key}}}}}", value)
    missing = re.findall(r"\{\{([A-Z_]+)\}\}", result)
    if missing:
        raise SystemExit(f"Unresolved template placeholders: {', '.join(sorted(set(missing)))}")
    return result


def main() -> int:
    profile = load_json(PROFILE)
    template = TEMPLATE.read_text(encoding="utf-8")
    username = profile["username"]

    output = render(
        template,
        {
            "FEATURED_PROJECTS_TABLE": build_featured_table(
                username, profile["featured_projects"]
            ),
            "RELEASE_BADGES": build_release_badges(username, profile["release_badges"]),
            "STATS_BADGES": build_stats_badges(username, profile["stats_repos"]),
        },
    )

    OUTPUT.write_text(output, encoding="utf-8", newline="\n")
    print(f"Wrote {OUTPUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())