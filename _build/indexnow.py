"""Signale à IndexNow les pages publiées. Avec --since, limite l'envoi aux changements."""
import argparse
import json
import subprocess
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parent.parent
HOST = "studio-flexarion.github.io"


def published_urls(since):
    current = set((ROOT / "sitemap.txt").read_text(encoding="utf-8").splitlines())
    if not since:
        return sorted(current)
    previous = set(subprocess.check_output(
        ["git", "show", f"{since}:sitemap.txt"], cwd=ROOT, encoding="utf-8"
    ).splitlines())
    changed = set(subprocess.check_output(
        ["git", "diff", "--name-only", "--no-renames", "-z", since, "HEAD", "--", "*.html"],
        cwd=ROOT, encoding="utf-8"
    ).split("\0"))
    urls = current ^ previous
    for url in current & previous:
        path = urlsplit(url).path.lstrip("/")
        if not path or path.endswith("/"):
            path += "index.html"
        if path in changed:
            urls.add(url)
    return sorted(urls)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--since", help="Commit du déploiement précédent")
    parser.add_argument("--dry-run", action="store_true", help="Afficher les URL sans les envoyer")
    args = parser.parse_args()
    urls = published_urls(args.since)
    if args.dry_run or not urls:
        print(f"{len(urls)} URL à signaler", *urls, sep="\n")
        return
    key = (ROOT / "_build/indexnow.key").read_text().strip()
    payload = {"host": HOST, "key": key, "keyLocation": f"https://{HOST}/{key}.txt", "urlList": urls}
    request = urllib.request.Request("https://api.indexnow.org/indexnow", data=json.dumps(payload).encode(),
                                     headers={"Content-Type": "application/json; charset=utf-8"})
    with urllib.request.urlopen(request, timeout=30) as response:
        print(f"IndexNow a reçu {len(urls)} URL (HTTP {response.status}).")


if __name__ == "__main__":
    main()
