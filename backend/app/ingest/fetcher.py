"""HTTP-загрузка с паузой между запросами к одному сайту и учётом robots.txt."""

import asyncio
import time
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

import httpx

USER_AGENT = "NewsStoriesBot/0.1 (+https://github.com/tempestme/experimental-1)"
DELAY_SECONDS = 1.0


class Fetcher:
    def __init__(self, client: httpx.AsyncClient, delay: float = DELAY_SECONDS):
        self.client = client
        self.delay = delay
        self._last: dict[str, float] = {}
        self._robots: dict[str, RobotFileParser | None] = {}

    async def get(self, url: str) -> httpx.Response:
        host = urlparse(url).netloc
        wait = self._last.get(host, 0) + self.delay - time.monotonic()
        if wait > 0:
            await asyncio.sleep(wait)
        self._last[host] = time.monotonic()
        return await self.client.get(url)

    async def allowed(self, url: str) -> bool:
        p = urlparse(url)
        if p.netloc not in self._robots:
            rp: RobotFileParser | None = None
            try:
                r = await self.get(f"{p.scheme}://{p.netloc}/robots.txt")
                if r.status_code == 200:
                    rp = RobotFileParser()
                    rp.parse(r.text.splitlines())
            except httpx.HTTPError:
                rp = None  # robots.txt недоступен — ограничений нет
            self._robots[p.netloc] = rp
        rp = self._robots[p.netloc]
        return True if rp is None else rp.can_fetch(USER_AGENT, url)


def make_client(transport: httpx.AsyncBaseTransport | None = None) -> httpx.AsyncClient:
    return httpx.AsyncClient(
        headers={"User-Agent": USER_AGENT},
        timeout=20,
        follow_redirects=True,
        transport=transport,
    )
