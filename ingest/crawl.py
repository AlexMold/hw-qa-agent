"""Live crawl: Playwright browser session against help.taxdome.com (English only).

Runs in Docker (python -m ingest --source=live). Extracts article/main DOM with noise
selectors, writes markdown + url: frontmatter per page, counts ok/fail/challenged.
A Cloudflare challenge ("Just a moment") or ok below the previous page count exits
non-zero WITHOUT overwriting the committed snapshot; CI falls back to snapshot mode.

A7 named limit: extraction is limited to article/main DOM with noise selectors;
navigation-unreachable articles, non-English subdomains and /core-setup-guide steps
2-5 are excluded (see docs/known-limits.md).
"""

from __future__ import annotations

import asyncio
import json
import os
import re
from pathlib import Path
from urllib.parse import urlparse

from ingest.chunk import parse_frontmatter

ALLOWED_HOST = "help.taxdome.com"
UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36"
)

# In-browser DOM -> markdown extraction (article/main, noise selectors removed).
EXTRACT_JS = r"""
() => {
  const NOISE = /no-print|readMeter|_sticky_|breadcrumb|share|tableOfContents|_toc/i;
  const art = document.querySelector('article');
  const main = document.querySelector('main') || document.body;
  const root = (art || main).cloneNode(true);
  root.querySelectorAll('nav,header,footer,script,style,noscript,svg,button,form,[class*=no-print],[class*=readMeter],[class*=breadcrumb]').forEach((n) => n.remove());
  root.querySelector('h1')?.remove();
  const out = [];
  const text = (t) => { const s = t.replace(/\s+/g, ' '); if (s.trim()) out.push(s); };
  const block = () => out.push('\n\n');
  const walk = (n) => {
    if (n.nodeType === 3) return text(n.nodeValue);
    if (n.nodeType !== 1) return;
    const tag = n.tagName;
    if (NOISE.test(n.className || '')) return;
    if (/^H[1-6]$/.test(tag)) { const t = n.innerText.replace(/\s+/g, ' ').trim(); if (t) out.push(`\n\n${'#'.repeat(+tag[1])} ${t}\n\n`); return; }
    if (tag === 'IMG') { const src = n.currentSrc || n.src; const alt = (n.alt || '').trim(); if (src && !src.startsWith('data:') && !/\/icons\//.test(src)) out.push(`![${alt}](${src})`); return; }
    if (tag === 'BR') { out.push('\n'); return; }
    if (tag === 'HR') { out.push('\n\n---\n\n'); return; }
    if (tag === 'TABLE') { block(); [...n.querySelectorAll('tr')].forEach((tr) => { const cells = [...tr.children].map((c) => c.innerText.replace(/\s+/g, ' ').trim()); if (cells.join('')) out.push('| ' + cells.join(' | ') + ' |\n'); }); block(); return; }
    if (tag === 'PRE') { const t = n.innerText.trim(); if (t) out.push(`\n\n\`\`\`\n${t}\n\`\`\`\n\n`); return; }
    if (tag === 'LI') { const t = n.innerText.replace(/\s+/g, ' ').trim(); if (t) out.push('\n- ' + t); return; }
    if (/^(UL|OL)$/.test(tag)) { n.childNodes.forEach(walk); out.push('\n'); return; }
    if (/^(P|DIV|SECTION|BLOCKQUOTE|ARTICLE|MAIN|TR|TD|TH|DD|DT|FIGURE|FIGCAPTION)$/.test(tag)) { block(); n.childNodes.forEach(walk); block(); return; }
    n.childNodes.forEach(walk);
  };
  root.childNodes.forEach(walk);
  const tidy = (md) => md.split(/(^```[\s\S]*?^```)/m).map((part, i) => i % 2 ? part : part.replace(/[ \t]{2,}/g, ' ').replace(/ +([,.;:!?])/g, '$1')).join('');
  return {
    title: document.title,
    h1: document.querySelector('h1')?.innerText.replace(/\s+/g, ' ').trim() || null,
    category: (document.querySelector('a[href*="/category/"]')?.innerText || '').trim().split('\n')[0].trim() || null,
    challenged: /just a moment/i.test(document.title),
    markdown: tidy(out.join('')).replace(/[ \t]+\n/g, '\n').replace(/\n{3,}/g, '\n\n').replace(/\n*### Was this article helpful\?\s*\n*Thank you for your feedback!?\s*$/i, '').trim(),
  };
}
"""


def corpus_urls(corpus_dir: Path) -> list[str]:
    """Known page set from the committed corpus frontmatter (help.taxdome.com, en)."""
    urls: list[str] = []
    for path in sorted(corpus_dir.glob("*.md")):
        fm, _ = parse_frontmatter(path.read_text(encoding="utf-8"))
        url = fm.get("url") or fm.get("source") or ""
        if url and urlparse(url).hostname == ALLOWED_HOST:
            urls.append(url)
    return urls


def _slug(url: str) -> str:
    path = urlparse(url).path
    slug = re.sub(r"[/?&=]+", "_", path.lstrip("/"))[:120]
    return slug or "home"


async def crawl_pages(
    urls: list[str], out_dir: Path, concurrency: int = 5, headless: bool | None = None
) -> dict:
    """Crawl urls through a real Chromium session; write markdown + url: frontmatter.

    INGEST_HEADLESS=0 runs headed (use xvfb-run in Docker) - a headed browser can
    pass the Cloudflare managed challenge that blocks headless (Q13/A-11).
    INGEST_STORAGE_STATE=<path.json> optionally reuses a captured browser session
    (D011). A challenged page gets up to 30 s to auto-resolve before counting.
    """
    from playwright.async_api import async_playwright

    if headless is None:
        headless = os.environ.get("INGEST_HEADLESS", "1") != "0"
    concurrency = int(os.environ.get("INGEST_CONCURRENCY", str(concurrency)))
    storage_state = os.environ.get("INGEST_STORAGE_STATE") or None

    out_dir.mkdir(parents=True, exist_ok=True)
    stats = {"ok": 0, "fail": 0, "challenged": 0}
    pages: list[dict] = []
    errors: list[dict] = []
    sem = asyncio.Semaphore(concurrency)

    async with async_playwright() as pw:
        browser = await pw.chromium.launch(
            headless=headless,
            args=["--disable-blink-features=AutomationControlled", "--disable-dev-shm-usage"],
        )
        ctx = await browser.new_context(
            user_agent=UA, locale="en-US", storage_state=storage_state
        )

        async def worker(url: str) -> None:
            async with sem:
                page = await ctx.new_page()
                try:
                    resp = await page.goto(url, wait_until="domcontentloaded", timeout=45000)
                    # a managed challenge may auto-resolve in a real browser session
                    for _ in range(60):
                        if "just a moment" not in (await page.title()).lower():
                            break
                        await page.wait_for_timeout(500)
                    d = await page.evaluate(EXTRACT_JS)
                    if d["challenged"]:
                        stats["challenged"] += 1
                        errors.append({"url": url, "reason": "challenge"})
                        return
                    status = resp.status if resp else 0
                    if status != 200 or not d["h1"]:
                        stats["fail"] += 1
                        errors.append({"url": url, "reason": f"status {status} h1 {d['h1']}"})
                        return
                    rel = f"{_slug(url)}.md"
                    fm = (
                        f"---\nurl: {url}\ncategory: {d['category'] or '-'}\n"
                        f"title: {(d['h1'] or '').replace(chr(10), ' ')}\n---\n\n"
                    )
                    (out_dir / rel).write_text(f"{fm}# {d['h1']}\n\n{d['markdown']}\n", encoding="utf-8")
                    stats["ok"] += 1
                    pages.append({"url": url, "path": f"corpus/{rel}"})
                except Exception as exc:  # noqa: BLE001 - report per-page failure
                    stats["fail"] += 1
                    errors.append({"url": url, "reason": str(exc).split("\n")[0][:120]})
                finally:
                    await page.close()

        await asyncio.gather(*(worker(u) for u in urls))
        await browser.close()

    return {
        "browser": "playwright",
        "docker": _in_docker(),
        "ok": stats["ok"],
        "fail": stats["fail"],
        "challenged": stats["challenged"],
        "pages": pages,
        "errors": errors,
    }


def _in_docker() -> bool:
    if Path("/.dockerenv").exists():
        return True
    cgroup = Path("/proc/1/cgroup")
    return cgroup.exists() and "docker" in cgroup.read_text()


def run_live(
    corpus_dir: Path, index_dir: Path, limit: int = 0, urls: list[str] | None = None
) -> int:
    """Live rebuild: crawl to staging, refuse on challenge, else update corpus + index.

    limit > 0 crawls only the first N known URLs (evidence sampling); the yield
    guard then compares against that sample. urls overrides the corpus-derived
    URL set (challenge fixture). INGEST_REPORT_PATH, when set, receives the full
    crawl report JSON on the challenged path.
    """
    import shutil

    from ingest.__main__ import rebuild_snapshot

    if urls is None:
        urls = corpus_urls(corpus_dir)
    if limit > 0:
        urls = urls[:limit]
    prev_pages = len(urls)
    staging = corpus_dir.parent / "corpus.live"
    shutil.rmtree(staging, ignore_errors=True)
    report = asyncio.run(crawl_pages(urls, staging))

    challenged = report["challenged"] > 0 or report["ok"] < prev_pages
    if challenged:
        report.update(
            exit_code=1,
            diagnostic=(
                f"live crawl degraded: ok={report['ok']} challenged={report['challenged']} "
                f"fail={report['fail']} of {prev_pages}; committed snapshot untouched"
            ),
            ci_fallback="snapshot",
            alert=True,
        )
        print(report["diagnostic"])
        report_path = os.environ.get("INGEST_REPORT_PATH")
        if report_path:
            Path(report_path).write_text(json.dumps(report, indent=1))
        shutil.rmtree(staging, ignore_errors=True)
        return 1

    # Successful crawl: promote crawled pages into the committed corpus, rebuild index.
    for md in staging.glob("*.md"):
        shutil.copyfile(md, corpus_dir / md.name)
    shutil.rmtree(staging, ignore_errors=True)
    return rebuild_snapshot(corpus_dir, index_dir)


def write_evidence(path: Path, report: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=1))
