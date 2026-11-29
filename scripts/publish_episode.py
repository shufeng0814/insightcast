#!/usr/bin/env python3
"""
Register or update an episode in data/episodes.json and optionally push to GitHub Pages.
Usage:
  python3 publish_episode.py <episode_slug> [--push]
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    parser = argparse.ArgumentParser(description="Publish an episode into data/episodes.json")
    parser.add_argument("slug", help="Episode folder name under episodes/")
    parser.add_argument("--push", action="store_true", help="Git add, commit, and push to origin")
    args = parser.parse_args()

    ep_file = ROOT / "episodes" / args.slug / "episode.json"
    if not ep_file.exists():
        print(f"Error: {ep_file} does not exist.", file=sys.stderr)
        sys.exit(1)

    ep = json.loads(ep_file.read_text(encoding="utf-8"))
    index_file = ROOT / "data" / "episodes.json"
    index_file.parent.mkdir(parents=True, exist_ok=True)

    if index_file.exists():
        index_data = json.loads(index_file.read_text(encoding="utf-8"))
    else:
        index_data = {"site": {"name": "听见逻辑 · InsightCast", "tagline": "听懂内容，看透底层逻辑。"}, "episodes": []}

    entry = {
        "slug": ep["slug"],
        "issue_no": ep["issue_no"],
        "type": ep["type"],
        "type_label": ep["type_label"],
        "date": ep["date"],
        "author": ep.get("author", ""),
        "title": ep["title"],
        "takeaway": ep["takeaway"],
        "cover": ep["cover"],
        "podcast_duration": ep["podcast_duration"],
        "podcast_mode": ep["podcast_mode"],
        "density": ep["density"],
    }
    if ep.get("series"):
        entry["series"] = ep["series"]

    episodes = [e for e in index_data.get("episodes", []) if e["slug"] != ep["slug"]]
    episodes.insert(0, entry)
    index_data["episodes"] = episodes
    index_file.write_text(json.dumps(index_data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Updated {index_file} with '{ep['slug']}' (total {len(episodes)} episodes).")

    if args.push:
        subprocess.run(["git", "-C", str(ROOT), "add", "-A"], check=True)
        subprocess.run(["git", "-C", str(ROOT), "commit", "-m", f"Publish episode: {ep['issue_no']} {ep['title']}"], check=True)
        subprocess.run(["git", "-C", str(ROOT), "push"], check=True)
        print("Pushed to GitHub! GitHub Pages will refresh in ~30-60 seconds.")


if __name__ == "__main__":
    main()
