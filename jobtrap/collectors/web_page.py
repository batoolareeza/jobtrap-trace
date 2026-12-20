"""Polite collector for ONE public web page: respects robots.txt, identifies itself,
rate limits, and snapshots the raw HTML before anything is parsed."""
import time
import urllib.robotparser
from urllib.parse import urlparse

from ..security import validate_public_url
from ..snapshot import save_snapshot
from .base import Collector

USER_AGENT = "JobTrapTrace-student-research/0.1 (Air University NCSA semester project)"
MAX_RESPONSE_BYTES = 2_000_000


class WebPageCollector(Collector):
    name = "web_page"

    def __init__(self, data_dir, delay_seconds: float = 3.0, respect_robots: bool = True, fetch=None):
        super().__init__(data_dir)
        self.delay = delay_seconds
        self.respect_robots = respect_robots
        self._fetch = fetch or self._default_fetch
        self._last = 0.0

    @staticmethod
    def _default_fetch(url: str) -> bytes:
        import requests
        validate_public_url(url, resolve_dns=True)
        with requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=20, stream=True) as r:
            r.raise_for_status()
            validate_public_url(r.url, resolve_dns=True)
            chunks: list[bytes] = []
            total = 0
            for chunk in r.iter_content(chunk_size=65536):
                if not chunk:
                    continue
                total += len(chunk)
                if total > MAX_RESPONSE_BYTES:
                    raise ValueError("Remote page exceeds maximum allowed size")
                chunks.append(chunk)
            return b"".join(chunks)

    def allowed(self, url: str) -> bool:
        if not self.respect_robots:
            return True
        p = urlparse(url)
        rp = urllib.robotparser.RobotFileParser(f"{p.scheme}://{p.netloc}/robots.txt")
        try:
            rp.read()
        except Exception:
            return False          # cannot confirm permission, so do not fetch
        return rp.can_fetch(USER_AGENT, url)

    def collect(self, url: str) -> list[dict]:
        url = validate_public_url(url, resolve_dns=False)
        if not self.allowed(url):
            raise PermissionError("Target site policy does not allow automated fetching")
        wait = self.delay - (time.time() - self._last)
        if wait > 0:
            time.sleep(wait)
        content = self._fetch(url)
        self._last = time.time()
        return [save_snapshot(content, self.data_dir, source=url, kind="html", ext="html")]
