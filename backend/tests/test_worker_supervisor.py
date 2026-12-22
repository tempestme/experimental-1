import asyncio

import pytest

from app.workers.supervisor import supervise


async def test_worker_is_restarted_after_crash_with_growing_pause():
    calls, pauses = [], []

    async def flaky_worker():
        calls.append(1)
        if len(calls) < 4:
            raise ConnectionError("connection to Supabase pooler lost")
        raise asyncio.CancelledError  # имитация остановки API

    async def fake_sleep(seconds):
        pauses.append(seconds)

    with pytest.raises(asyncio.CancelledError):
        await supervise(flaky_worker, sleep=fake_sleep)
    assert len(calls) == 4  # упал три раза — три перезапуска
    assert pauses == [2.0, 4.0, 8.0]


async def test_worker_that_returns_is_also_restarted():
    calls = []

    async def worker():
        calls.append(1)
        if len(calls) == 2:
            raise asyncio.CancelledError

    async def no_sleep(_):
        return None

    with pytest.raises(asyncio.CancelledError):
        await supervise(worker, sleep=no_sleep)
    assert len(calls) == 2


async def test_backoff_resets_after_long_healthy_run():
    now = [0.0]
    pauses = []
    runs = iter([1, 1, 1000, 1])  # сколько секунд проработал воркер перед падением

    async def worker():
        try:
            now[0] += next(runs)
        except StopIteration:
            raise asyncio.CancelledError from None
        raise ConnectionError("lost")

    async def fake_sleep(seconds):
        pauses.append(seconds)

    with pytest.raises(asyncio.CancelledError):
        await supervise(worker, sleep=fake_sleep, clock=lambda: now[0])
    assert pauses == [2.0, 4.0, 2.0, 4.0]  # после долгой нормальной работы — снова 2 с
