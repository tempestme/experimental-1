"""Сбор из командной строки, без очереди: `make ingest FEED=meduza` или `make ingest FEED=all`.

FEED — код издания (slug). all — все ленты включённых изданий, кроме лент в режиме «Вручную».
"""

import asyncio
import sys

from sqlalchemy import select

from app.db.models import Feed, Outlet
from app.db.session import SessionLocal, engine
from app.ingest.collect import collect_feed


async def main(target: str) -> int:
    async with SessionLocal() as session:
        query = select(Feed).join(Outlet).where(Outlet.is_active)
        query = (
            query.where(Feed.mode == "auto")
            if target == "all"
            else query.where(Outlet.slug == target)
        )
        feeds = (await session.scalars(query.order_by(Feed.name))).all()
        if not feeds:
            print(f"Нет лент для «{target}»")
            return 1
        for feed in feeds:
            run = await collect_feed(session, feed.id, "manual")
            status = f"ошибка: {run.error}" if run.error else "ок"
            print(
                f"{feed.name}: в ленте {run.links_total}, новых {run.links_new}, "
                f"загружено {run.fetched_ok}, пропущено {run.skipped}, "
                f"ошибок {run.failed} — {status}"
            )
    await engine.dispose()
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "all")))
