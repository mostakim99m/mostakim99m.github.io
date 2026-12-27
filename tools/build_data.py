"""Builds data.json from apps.json: which repos are public, and each one's latest release.

A repo that is private (or missing) is marked "public": false, and the site shows no links for it.
Runs in GitHub Actions with GITHUB_TOKEN; locally it uses `gh auth token` if GITHUB_TOKEN is not set.
"""
import json
import os
import subprocess
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
token = os.environ.get("GITHUB_TOKEN") or subprocess.run(
    ["gh", "auth", "token"], capture_output=True, text=True).stdout.strip()


def get(path):
    req = urllib.request.Request("https://api.github.com/" + path, headers={
        "Accept": "application/vnd.github+json",
        **({"Authorization": "Bearer " + token} if token else {}),
    })
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise


def main():
    with open(os.path.join(ROOT, "apps.json"), encoding="utf-8") as f:
        data = json.load(f)
    owner = data["owner"]
    for app in data["apps"]:
        for p in app["platforms"]:
            repo = get(f"repos/{owner}/{p['repo']}")
            p["public"] = bool(repo) and not repo.get("private", True)
            p["source"] = f"https://github.com/{owner}/{p['repo']}"
            if not p["public"] or p["kind"] == "web":
                continue
            rel = get(f"repos/{owner}/{p['repo']}/releases/latest")
            if not rel:
                continue
            p["version"] = rel["tag_name"].lstrip("v")
            for a in rel.get("assets", []):
                name, url = a["name"], a["browser_download_url"]
                # an app for both systems has one release with both files: each row gets only its own
                if p["kind"] == "android":
                    if name.endswith(".apk"):
                        p["apk"] = url
                elif name.endswith(".exe"):
                    p["installer"] = url
                elif name.endswith(".zip") and "Portable" in name:
                    p["portable"] = url
            p["release"] = rel["html_url"]
    with open(os.path.join(ROOT, "data.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
        f.write("\n")
    for app in data["apps"]:
        print(app["name"], [(p["kind"], p.get("version"), p["public"]) for p in app["platforms"]])


if __name__ == "__main__":
    main()
