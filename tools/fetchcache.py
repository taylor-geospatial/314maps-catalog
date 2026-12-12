#!/usr/bin/env python3
"""Conditional-GET JSON fetcher with an on-disk cache under `.cache/`.

314maps holds no data, so both build scripts read every collection's metadata
from the upstream published catalogs over HTTP. That is ~80 requests per build,
so responses are cached and revalidated with `If-None-Match` / an
`If-Modified-Since` built from the stored `Last-Modified`. A warm cache against
unchanged upstreams costs 80 cheap `304 Not Modified` round-trips.

The cache is keyed by URL, stores the body and the validators side by side, and
is safe to delete at any time. `.cache/` is gitignored.
"""

import concurrent.futures
import hashlib
import json
import time
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CACHE_DIR = ROOT / ".cache"
USER_AGENT = "314maps-catalog/0.1 (+https://github.com/tge-labs/314maps-catalog)"


class FetchError(RuntimeError):
    """Raised when a URL could not be fetched and no cached copy exists."""


class JsonFetcher:
    """Fetches JSON documents, revalidating a local cache."""

    def __init__(self, cache_dir=None, use_cache=True, refresh=False, timeout=45.0,
                 retries=3, client=None):
        self.cache_dir = Path(cache_dir) if cache_dir else DEFAULT_CACHE_DIR
        self.use_cache = use_cache
        self.refresh = refresh
        self.retries = retries
        self._owns_client = client is None
        self._client = client or httpx.Client(
            timeout=timeout,
            follow_redirects=True,
            headers={"User-Agent": USER_AGENT},
            limits=httpx.Limits(max_connections=8, max_keepalive_connections=8),
        )
        if self.use_cache:
            self.cache_dir.mkdir(parents=True, exist_ok=True)
        # Build stats, reported by the callers.
        self.stats = {"hit": 0, "revalidated": 0, "downloaded": 0, "error": 0}

    # -- lifecycle ----------------------------------------------------------

    def close(self):
        if self._owns_client:
            self._client.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
        return False

    # -- cache paths --------------------------------------------------------

    def _paths(self, url):
        key = hashlib.sha256(url.encode("utf-8")).hexdigest()[:32]
        return self.cache_dir / f"{key}.json", self.cache_dir / f"{key}.meta.json"

    def _read_cache(self, url):
        body_path, meta_path = self._paths(url)
        if not (body_path.exists() and meta_path.exists()):
            return None, None
        try:
            return json.loads(body_path.read_text()), json.loads(meta_path.read_text())
        except (json.JSONDecodeError, OSError):
            return None, None

    def _write_cache(self, url, doc, headers):
        if not self.use_cache:
            return
        body_path, meta_path = self._paths(url)
        meta = {
            "url": url,
            "etag": headers.get("etag"),
            "last_modified": headers.get("last-modified"),
            "fetched": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
        body_path.write_text(json.dumps(doc, ensure_ascii=False))
        meta_path.write_text(json.dumps(meta, indent=2))

    def _touch_cache(self, url, meta):
        if not self.use_cache:
            return
        _body_path, meta_path = self._paths(url)
        meta["fetched"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        meta_path.write_text(json.dumps(meta, indent=2))

    # -- fetching -----------------------------------------------------------

    def get_json(self, url, local_fallback=None):
        """Return the JSON document at `url`.

        `local_fallback` is an optional Path tried when the network fails and
        nothing is cached, so a build can still run fully offline against local
        clones of the upstream catalogs.
        """
        cached_doc, cached_meta = (None, None)
        if self.use_cache and not self.refresh:
            cached_doc, cached_meta = self._read_cache(url)

        headers = {}
        if cached_meta:
            if cached_meta.get("etag"):
                headers["If-None-Match"] = cached_meta["etag"]
            if cached_meta.get("last_modified"):
                headers["If-Modified-Since"] = cached_meta["last_modified"]

        last_exc = None
        for attempt in range(self.retries):
            try:
                resp = self._client.get(url, headers=headers)
                if resp.status_code == 304 and cached_doc is not None:
                    self.stats["revalidated"] += 1
                    self._touch_cache(url, cached_meta)
                    return cached_doc
                resp.raise_for_status()
                doc = resp.json()
                self.stats["downloaded"] += 1
                self._write_cache(url, doc, resp.headers)
                return doc
            except Exception as exc:  # noqa: BLE001 - retried, then reported
                last_exc = exc
                if attempt + 1 < self.retries:
                    time.sleep(0.4 * (2 ** attempt))

        if cached_doc is not None:
            self.stats["hit"] += 1
            return cached_doc
        if local_fallback is not None and Path(local_fallback).exists():
            self.stats["hit"] += 1
            return json.loads(Path(local_fallback).read_text())
        self.stats["error"] += 1
        raise FetchError(f"{url}: {last_exc}")

    def get_many(self, jobs, concurrency=6):
        """Fetch many URLs concurrently.

        `jobs` is an iterable of `(key, url, local_fallback)`. Returns
        `(results, errors)` where results maps key -> document and errors maps
        key -> error string. Concurrency is kept low on purpose: these are
        someone else's public buckets.
        """
        results = {}
        errors = {}
        jobs = list(jobs)
        with concurrent.futures.ThreadPoolExecutor(max_workers=concurrency) as pool:
            futures = {
                pool.submit(self.get_json, url, fallback): key
                for key, url, fallback in jobs
            }
            for fut in concurrent.futures.as_completed(futures):
                key = futures[fut]
                try:
                    results[key] = fut.result()
                except Exception as exc:  # noqa: BLE001 - collected and reported
                    errors[key] = str(exc)
        return results, errors

    def stats_line(self):
        s = self.stats
        return (
            f"fetch: {s['downloaded']} downloaded, {s['revalidated']} revalidated (304), "
            f"{s['hit']} served from cache/local, {s['error']} failed"
        )


class TextFetcher(JsonFetcher):
    """Conditional-GET fetcher for plain-text documents (Markdown, etc).

    Same cache directory and conditional-GET protocol as `JsonFetcher`, but
    the body is stored and returned as raw text rather than parsed JSON.
    Cache keys are the URL's sha256, same as `JsonFetcher`, so a Markdown file
    and a `collection.json` never collide (different URLs hash differently).
    """

    def _read_cache(self, url):
        body_path, meta_path = self._paths(url)
        if not (body_path.exists() and meta_path.exists()):
            return None, None
        try:
            return body_path.read_text(), json.loads(meta_path.read_text())
        except OSError:
            return None, None

    def _write_cache(self, url, text, headers):
        if not self.use_cache:
            return
        body_path, meta_path = self._paths(url)
        meta = {
            "url": url,
            "etag": headers.get("etag"),
            "last_modified": headers.get("last-modified"),
            "fetched": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
        body_path.write_text(text)
        meta_path.write_text(json.dumps(meta, indent=2))

    def get_json(self, url, local_fallback=None):
        """Return the text document at `url` (name kept for `get_many` reuse)."""
        cached_doc, cached_meta = (None, None)
        if self.use_cache and not self.refresh:
            cached_doc, cached_meta = self._read_cache(url)

        headers = {}
        if cached_meta:
            if cached_meta.get("etag"):
                headers["If-None-Match"] = cached_meta["etag"]
            if cached_meta.get("last_modified"):
                headers["If-Modified-Since"] = cached_meta["last_modified"]

        last_exc = None
        for attempt in range(self.retries):
            try:
                resp = self._client.get(url, headers=headers)
                if resp.status_code == 304 and cached_doc is not None:
                    self.stats["revalidated"] += 1
                    self._touch_cache(url, cached_meta)
                    return cached_doc
                resp.raise_for_status()
                text = resp.text
                self.stats["downloaded"] += 1
                self._write_cache(url, text, resp.headers)
                return text
            except Exception as exc:  # noqa: BLE001 - retried, then reported
                last_exc = exc
                if attempt + 1 < self.retries:
                    time.sleep(0.4 * (2 ** attempt))

        if cached_doc is not None:
            self.stats["hit"] += 1
            return cached_doc
        if local_fallback is not None and Path(local_fallback).exists():
            self.stats["hit"] += 1
            return Path(local_fallback).read_text()
        self.stats["error"] += 1
        raise FetchError(f"{url}: {last_exc}")

    def get_text(self, url, local_fallback=None):
        return self.get_json(url, local_fallback=local_fallback)
