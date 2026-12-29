import json
import os
import urllib.request
from datetime import datetime, timezone

USERNAME = "aastha-aryal"
README_PATH = "README.md"
START = "<!-- LATEST_REPOS_START -->"
END = "<!-- LATEST_REPOS_END -->"

def get_repositories():
    url = f"https://api.github.com/users/{USERNAME}/repos?per_page=100&sort=pushed&type=owner"
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "github-profile-readme-updater",
            "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))

def make_section(repositories):
    repos = [
        repo for repo in repositories
        if not repo.get("fork")
        and not repo.get("archived")
        and repo.get("name") != USERNAME
        and not repo.get("private")
    ]
    repos.sort(key=lambda repo: repo.get("pushed_at") or "", reverse=True)
    repos = repos[:6]

    if not repos:
        return "_No public repositories found yet._"

    rows = [
        "| Repository | Description | Main language | Last updated |",
        "|---|---|---|---|",
    ]
    for repo in repos:
        name = repo.get("name", "Repository")
        url = repo.get("html_url", f"https://github.com/{USERNAME}")
        description = (repo.get("description") or "No description added").replace("|", "\\|").replace("\n", " ")
        language = repo.get("language") or "Not specified"
        pushed = repo.get("pushed_at")
        updated = "—"
        if pushed:
            try:
                updated = datetime.fromisoformat(pushed.replace("Z", "+00:00")).strftime("%b %Y")
            except ValueError:
                pass
        rows.append(f"| [{name}]({url}) | {description} | {language} | {updated} |")
    return "\n".join(rows) + f"\n\n[View all repositories](https://github.com/{USERNAME}?tab=repositories)"

def main():
    with open(README_PATH, "r", encoding="utf-8") as file:
        readme = file.read()
    if START not in readme or END not in readme:
        raise RuntimeError("Could not find the latest-repositories markers in README.md")
    repositories = get_repositories()
    section = make_section(repositories)
    before, remainder = readme.split(START, 1)
    _, after = remainder.split(END, 1)
    updated = before + START + "\n" + section + "\n" + END + after
    with open(README_PATH, "w", encoding="utf-8") as file:
        file.write(updated)

if __name__ == "__main__":
    main()
