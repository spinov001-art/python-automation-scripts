"""URL Checker — find broken links in bulk."""
import urllib.request
import concurrent.futures
import time
from pathlib import Path

def check_url(url: str, timeout: int = 10) -> dict:
    try:
        req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "URLChecker/1.0"})
        resp = urllib.request.urlopen(req, timeout=timeout)
        return {"url": url, "status": resp.status, "ok": True}
    except urllib.error.HTTPError as e:
        return {"url": url, "status": e.code, "ok": e.code < 400}
    except Exception as e:
        return {"url": url, "status": 0, "ok": False, "error": str(e)}

def check_urls(urls: list[str], workers: int = 5) -> list[dict]:
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
        futures = {ex.submit(check_url, url): url for url in urls}
        for f in concurrent.futures.as_completed(futures):
            results.append(f.result())
    return results

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", required=True, help="File with URLs (one per line)")
    parser.add_argument("--workers", type=int, default=5)
    args = parser.parse_args()
    urls = [l.strip() for l in Path(args.file).read_text().splitlines() if l.strip()]
    results = check_urls(urls, args.workers)
    broken = [r for r in results if not r["ok"]]
    print(f"Checked {len(results)} URLs: {len(results)-len(broken)} OK, {len(broken)} broken")
    for r in broken:
        print(f"  BROKEN: {r['url']} ({r.get('status', 'error')})")
