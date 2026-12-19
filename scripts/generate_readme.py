#!/usr/bin/env python3
"""Generate README.md for the GitHub profile from README.template.md and profile.json."""

from __future__ import annotations

import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "README.template.md"
PROFILE = ROOT / "profile.json"
OUTPUT = ROOT / "README.md"
API = "https://api.github.com"
USER_AGENT = "n3vzery-profile-readme-generator"

LANGUAGE_STACK = {
    "Python": "Python",
    "Rust": "Rust",
    "JavaScript": "JavaScript",
    "TypeScript": "JavaScript",
    "C++": "C++",
    "C": "C",
    "Go": "Go",
    "Shell": "Shell",
}


def load_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def api_request(url: str) -> object | None:
    token = __import__("os").environ.get("GITHUB_TOKEN")
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": USER_AGENT,
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        print(f"warning: failed to fetch {url}: {exc}", file=sys.stderr)
        return None


def fetch_user(username: str) -> dict | None:
    data = api_request(f"{API}/users/{username}")
    return data if isinstance(data, dict) else None


def fetch_user_repos(username: str) -> list[dict]:
    repos: list[dict] = []
    page = 1
    while True:
        data = api_request(
            f"{API}/users/{username}/repos?per_page=100&page={page}&sort=updated"
        )
        if not isinstance(data, list) or not data:
            break
        repos.extend(data)
        if len(data) < 100:
            break
        page += 1
    return repos


def fetch_repo(username: str, repo: str) -> dict | None:
    data = api_request(f"{API}/repos/{username}/{repo}")
    return data if isinstance(data, dict) else None


def fetch_latest_release(username: str, repo: str) -> dict | None:
    data = api_request(f"{API}/repos/{username}/{repo}/releases/latest")
    return data if isinstance(data, dict) else None


def parse_github_time(value: str | None) -> datetime:
    if not value:
        return datetime.min
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")


def excluded_repos(profile: dict, username: str) -> set[str]:
    excluded = {username}
    excluded.update(profile.get("exclude_repos", []))
    return excluded


def repo_by_name(repos: list[dict]) -> dict[str, dict]:
    return {repo["name"]: repo for repo in repos}


def project_description(project: dict, repo_data: dict | None) -> str:
    if project.get("description"):
        return project["description"].strip()
    if repo_data and repo_data.get("description"):
        return repo_data["description"].strip()
    return "Open-source project"


def project_stack(project: dict, repo_data: dict | None) -> str:
    if project.get("stack"):
        return project["stack"]
    if repo_data and repo_data.get("language"):
        return LANGUAGE_STACK.get(repo_data["language"], repo_data["language"])
    return "Code"


def select_featured_projects(
    username: str,
    profile: dict,
    repos: list[dict],
) -> list[dict]:
    indexed = repo_by_name(repos)
    excluded = excluded_repos(profile, username)
    include_forks = profile.get("include_forks_in_featured", False)
    max_featured = profile.get("max_featured", 6)

    configured = profile.get("featured_projects") or profile.get("pinned_repos") or []
    selected: list[dict] = []
    seen: set[str] = set()

    for entry in configured:
        repo_name = entry["repo"]
        if repo_name in excluded or repo_name in seen:
            continue
        repo_data = indexed.get(repo_name)
        selected.append(
            {
                "repo": repo_name,
                "stack": project_stack(entry, repo_data),
                "description": project_description(entry, repo_data),
            }
        )
        seen.add(repo_name)
        if len(selected) >= max_featured:
            return selected

    if configured:
        return selected

    candidates = [
        repo
        for repo in repos
        if repo["name"] not in excluded
        and (include_forks or not repo.get("fork"))
        and not repo.get("archived")
    ]
    candidates.sort(
        key=lambda repo: (
            repo.get("stargazers_count", 0),
            parse_github_time(repo.get("pushed_at")),
        ),
        reverse=True,
    )

    for repo_data in candidates[:max_featured]:
        selected.append(
            {
                "repo": repo_data["name"],
                "stack": project_stack({}, repo_data),
                "description": project_description({}, repo_data),
            }
        )
    return selected


def build_featured_table(username: str, projects: list[dict]) -> str:
    lines = [
        "| Project | Description | Stack |",
        "| :--- | :--- | :---: |",
    ]
    for project in projects:
        repo = project["repo"]
        lines.append(
            f"| [**{repo}**](https://github.com/{username}/{repo}) "
            f"| {project['description']} | `{project['stack']}` |"
        )
    return "\n".join(lines)


def discover_release_repos(
    username: str,
    repos: list[dict],
    profile: dict,
    featured: list[dict],
) -> list[dict]:
    excluded = excluded_repos(profile, username)
    include_forks = profile.get("include_forks_in_releases", False)
    max_release_badges = profile.get("max_release_badges", 4)
    manual = profile.get("release_badges")

    if manual:
        repo_names = [entry["repo"] for entry in manual]
    else:
        featured_names = [project["repo"] for project in featured]
        other_names = [
            repo["name"]
            for repo in repos
            if repo["name"] not in excluded
            and repo["name"] not in featured_names
            and (include_forks or not repo.get("fork"))
        ]
        repo_names = featured_names + other_names

    releases: list[dict] = []
    seen: set[str] = set()
    for repo_name in repo_names:
        if repo_name in seen:
            continue
        seen.add(repo_name)
        release = fetch_latest_release(username, repo_name)
        if not release:
            continue
        tag = release.get("tag_name", "").lstrip("vV")
        if not tag:
            continue
        releases.append(
            {
                "repo": repo_name,
                "tag": tag,
                "published_at": release.get("published_at"),
                "url": release.get("html_url")
                or f"https://github.com/{username}/{repo_name}/releases/latest",
            }
        )

    featured_order = {project["repo"]: index for index, project in enumerate(featured)}
    releases.sort(
        key=lambda item: (
            featured_order.get(item["repo"], len(featured_order)),
            -parse_github_time(item.get("published_at")).timestamp(),
        )
    )
    return releases[:max_release_badges]


def escape_shields_text(text: str) -> str:
    return str(text).replace("-", "--").replace("_", "__")


def static_badge(
    label: str,
    message: str,
    *,
    style: str = "for-the-badge",
    logo: str | None = "github",
) -> str:
    label_part = escape_shields_text(label).replace(" ", "%20")
    message_part = escape_shields_text(message).replace(" ", "%20")
    url = (
        f"https://img.shields.io/badge/{label_part}-{message_part}-3b8ed0"
        f"?style={style}&labelColor=1a1a2e"
    )
    if logo:
        url += f"&logo={logo}"
    return url


def badge_img(label: str, message: str, alt: str) -> str:
    src = static_badge(label, message).replace("&", "&amp;")
    return f'<img src="{src}" alt="{alt}" />'


def format_commit_age(pushed_at: str | None) -> str:
    if not pushed_at:
        return "n/a"
    pushed = parse_github_time(pushed_at)
    now = datetime.now(UTC)
    days = (now.date() - pushed.date()).days
    if days == 0:
        return "today"
    if days == 1:
        return "yesterday"
    if days < 7:
        return f"{days}d ago"
    return pushed.strftime("%b %d")


def fetch_release_downloads(username: str, repo: str) -> int:
    data = api_request(f"{API}/repos/{username}/{repo}/releases?per_page=100")
    if not isinstance(data, list):
        return 0
    total = 0
    for release in data:
        for asset in release.get("assets", []):
            total += asset.get("download_count", 0)
    return total


def build_project_categories(username: str, categories: list[dict]) -> str:
    sections = []
    for category in categories:
        lines = [
            f"## {category['title']}",
            "",
            "| Project | Description | Language |",
            "| :--- | :--- | :---: |",
        ]
        for project in category["projects"]:
            repo = project["repo"]
            lines.append(
                f"| [**{repo}**](https://github.com/{username}/{repo}) "
                f"| {project['description']} | `{project['language']}` |"
            )
        sections.append("\n".join(lines))
    return "\n\n".join(sections)


def build_dynamic_release_badges(username: str, repos: list[str]) -> str:
    lines = []
    for repo in repos:
        img = (
            f"https://img.shields.io/github/v/release/{username}/{repo}"
            f"?style=flat-square&label={repo}&color=3b8ed0&labelColor=1a1a2e"
        )
        lines.append(f"[![{repo}]({img})](https://github.com/{username}/{repo}/releases/latest)")
    return "\n".join(lines)


def build_release_badges(releases: list[dict]) -> str:
    if not releases:
        return "_No published releases yet._"

    parts = []
    for release in releases:
        repo = release["repo"]
        tag = release["tag"]
        img = static_badge(repo, tag)
        parts.append(f"[![{repo} {tag}]({img})]({release['url']})")
    return "\n".join(parts)


def select_stats_repos(
    profile: dict,
    repos: list[dict],
    username: str,
    featured: list[dict],
) -> list[str]:
    manual = profile.get("stats_repos")
    if manual:
        return manual

    max_stats = profile.get("max_stats_repos", 3)
    featured_names = [project["repo"] for project in featured]
    if featured_names:
        return featured_names[:max_stats]

    excluded = excluded_repos(profile, username)
    candidates = [
        repo
        for repo in repos
        if repo["name"] not in excluded and not repo.get("fork") and not repo.get("archived")
    ]
    candidates.sort(
        key=lambda repo: (
            repo.get("stargazers_count", 0),
            parse_github_time(repo.get("pushed_at")),
        ),
        reverse=True,
    )
    return [repo["name"] for repo in candidates[:max_stats]]


def build_stats_badges(
    username: str,
    stats_repos: list[str],
    indexed: dict[str, dict],
) -> str:
    user = fetch_user(username) or {}
    followers = user.get("followers", 0)
    public_repos = user.get("public_repos", 0)

    account = "\n".join(
        [
            f"  {badge_img('Followers', followers, 'Followers')}",
            f"  {badge_img('Public Repos', public_repos, 'Public repos')}",
        ]
    )

    stars = "\n".join(
        f"  {badge_img(repo, indexed.get(repo, {}).get('stargazers_count', 0), f'{repo} stars')}"
        for repo in stats_repos
    )

    activity = "\n".join(
        f"  {badge_img(f'{repo} commit', format_commit_age(indexed.get(repo, {}).get('pushed_at')), f'{repo} last commit')}"
        for repo in stats_repos
    )

    downloads = "\n".join(
        f"  {badge_img(f'{repo} dl', fetch_release_downloads(username, repo), f'{repo} downloads')}"
        for repo in stats_repos
    )

    return f"""<p>
{account}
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

    mapping: dict[str, str] = {}
    if "{{PROJECT_CATEGORIES}}" in template:
        mapping["PROJECT_CATEGORIES"] = build_project_categories(
            username, profile["categories"]
        )
    if "{{RELEASE_BADGES}}" in template and profile.get("release_badges"):
        mapping["RELEASE_BADGES"] = build_dynamic_release_badges(
            username, profile["release_badges"]
        )

    needs_api = any(
        placeholder in template
        for placeholder in ("{{FEATURED_PROJECTS_TABLE}}", "{{STATS_BADGES}}")
    ) or ("{{RELEASE_BADGES}}" in template and "RELEASE_BADGES" not in mapping)
    if needs_api:
        repos = fetch_user_repos(username)
        featured = select_featured_projects(username, profile, repos)
        print(f"featured projects: {', '.join(p['repo'] for p in featured)}", file=sys.stderr)
        if "{{FEATURED_PROJECTS_TABLE}}" in template:
            mapping["FEATURED_PROJECTS_TABLE"] = build_featured_table(username, featured)
        if "{{RELEASE_BADGES}}" in template and "RELEASE_BADGES" not in mapping:
            releases = discover_release_repos(username, repos, profile, featured)
            mapping["RELEASE_BADGES"] = build_release_badges(releases)
        if "{{STATS_BADGES}}" in template:
            stats_repos = select_stats_repos(profile, repos, username, featured)
            mapping["STATS_BADGES"] = build_stats_badges(
                username, stats_repos, repo_by_name(repos)
            )

    output = render(template, mapping)
    OUTPUT.write_text(output, encoding="utf-8", newline="\n")
    print(f"Wrote {OUTPUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())