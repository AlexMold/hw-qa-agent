"""Corpus ingestion: two-mode rebuild (live Playwright crawl / committed snapshot).

Snapshot mode rebuilds the index offline from the committed corpus + embeddings
cache; live mode crawls help.taxdome.com through a real browser session in Docker.
"""
