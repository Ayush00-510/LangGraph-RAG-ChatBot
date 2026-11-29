import asyncio
import os
import re
import sqlite3
import threading
from contextlib import asynccontextmanager
from typing import Any, Iterable, Optional, Sequence

import aiosqlite
import libsql
from dotenv import load_dotenv

load_dotenv()

_PRAGMA_JOURNAL_RE = re.compile(r"^\s*PRAGMA\s+journal_mode\s*=[^;]*;?\s*$", re.IGNORECASE | re.MULTILINE)


class LibsqlCursorWrapper:
    """DB-API cursor wrapper adding iterator support for libsql cursors."""

    def __init__(self, cursor: Any, lock: threading.RLock) -> None:
        self._cur = cursor
        self._lock = lock

    def execute(self, sql: str, parameters: Sequence[Any] = ()) -> "LibsqlCursorWrapper":
        with self._lock:
            self._cur.execute(sql, parameters)
        return self

    def executemany(
        self, sql: str, seq_of_parameters: Iterable[Sequence[Any]]
    ) -> "LibsqlCursorWrapper":
        with self._lock:
            self._cur.executemany(sql, list(seq_of_parameters))
        return self

    def executescript(self, script: str) -> "LibsqlCursorWrapper":
        with self._lock:
            self._cur.executescript(script)
        return self

    def fetchone(self) -> Any:
        with self._lock:
            return self._cur.fetchone()

    def fetchmany(self, size: Optional[int] = None) -> list[Any]:
        with self._lock:
            if size is None:
                return self._cur.fetchmany()
            return self._cur.fetchmany(size)

    def fetchall(self) -> list[Any]:
        with self._lock:
            return self._cur.fetchall()

    def close(self) -> None:
        with self._lock:
            self._cur.close()

    def __iter__(self):
        return iter(self.fetchall())

    def __getattr__(self, name: str) -> Any:
        return getattr(self._cur, name)


class LibsqlConnectionWrapper:
    """Thread-safe sqlite3-compatible wrapper around a libsql Connection."""

    def __init__(self, conn: Any, *, is_remote: bool = False) -> None:
        self._conn = conn
        self._is_remote = is_remote
        self._lock = threading.RLock()

    def cursor(self) -> LibsqlCursorWrapper:
        with self._lock:
            return LibsqlCursorWrapper(self._conn.cursor(), self._lock)

    def execute(
        self, sql: str, parameters: Sequence[Any] = ()
    ) -> LibsqlCursorWrapper:
        cur = self.cursor()
        cur.execute(sql, parameters)
        return cur

    def executemany(
        self, sql: str, seq_of_parameters: Iterable[Sequence[Any]]
    ) -> LibsqlCursorWrapper:
        cur = self.cursor()
        cur.executemany(sql, seq_of_parameters)
        return cur

    def executescript(self, script: str) -> None:
        cleaned = _PRAGMA_JOURNAL_RE.sub("", script) if self._is_remote else script
        with self._lock:
            self._conn.executescript(cleaned)

    def commit(self) -> None:
        with self._lock:
            self._conn.commit()

    def rollback(self) -> None:
        with self._lock:
            self._conn.rollback()

    def close(self) -> None:
        with self._lock:
            self._conn.close()

    def __getattr__(self, name: str) -> Any:
        return getattr(self._conn, name)


class AsyncLibsqlCursor:
    """Async cursor adapter over LibsqlCursorWrapper for AsyncSqliteSaver."""

    def __init__(self, sync_cur: LibsqlCursorWrapper) -> None:
        self._cur = sync_cur
        self._rows: Optional[list[Any]] = None
        self._idx = 0

    async def execute(
        self, sql: str, parameters: Sequence[Any] = ()
    ) -> "AsyncLibsqlCursor":
        await asyncio.to_thread(self._cur.execute, sql, parameters)
        self._rows = None
        self._idx = 0
        return self

    async def executemany(
        self, sql: str, seq_of_parameters: Iterable[Sequence[Any]]
    ) -> "AsyncLibsqlCursor":
        await asyncio.to_thread(self._cur.executemany, sql, seq_of_parameters)
        self._rows = None
        self._idx = 0
        return self

    async def fetchone(self) -> Any:
        return await asyncio.to_thread(self._cur.fetchone)

    async def fetchall(self) -> list[Any]:
        return await asyncio.to_thread(self._cur.fetchall)

    async def close(self) -> None:
        await asyncio.to_thread(self._cur.close)

    def __aiter__(self) -> "AsyncLibsqlCursor":
        return self

    async def __anext__(self) -> Any:
        if self._rows is None:
            self._rows = await self.fetchall()
            self._idx = 0
        if self._idx >= len(self._rows):
            raise StopAsyncIteration
        row = self._rows[self._idx]
        self._idx += 1
        return row


class AsyncLibsqlConnection:
    """Async aiosqlite-compatible adapter over LibsqlConnectionWrapper."""

    def __init__(self, sync_conn: LibsqlConnectionWrapper) -> None:
        self._conn = sync_conn
        self._closed = False

    def is_alive(self) -> bool:
        return not self._closed

    @asynccontextmanager
    async def executescript(self, script: str):
        await asyncio.to_thread(self._conn.executescript, script)
        yield self

    @asynccontextmanager
    async def cursor(self):
        sync_cur = await asyncio.to_thread(self._conn.cursor)
        async_cur = AsyncLibsqlCursor(sync_cur)
        try:
            yield async_cur
        finally:
            await async_cur.close()

    @asynccontextmanager
    async def execute(self, sql: str, parameters: Sequence[Any] = ()):
        sync_cur = await asyncio.to_thread(self._conn.execute, sql, parameters)
        async_cur = AsyncLibsqlCursor(sync_cur)
        try:
            yield async_cur
        finally:
            await async_cur.close()

    async def commit(self) -> None:
        await asyncio.to_thread(self._conn.commit)

    async def rollback(self) -> None:
        await asyncio.to_thread(self._conn.rollback)

    async def close(self) -> None:
        if not self._closed:
            await asyncio.to_thread(self._conn.close)
            self._closed = True


def _get_turso_config() -> tuple[Optional[str], Optional[str]]:
    url = os.getenv("TURSO_DATABASE_URL")
    token = os.getenv("TURSO_AUTH_TOKEN")
    if url and url.startswith(("libsql://", "https://", "http://", "wss://", "ws://")) and not token:
        raise ValueError(
            "TURSO_AUTH_TOKEN is not set. Please add it to your .env file."
        )
    return url, token


def connect_libsql_from_env() -> Optional[LibsqlConnectionWrapper]:
    """Connect to Turso when TURSO_DATABASE_URL is configured; otherwise return None."""
    url, token = _get_turso_config()
    if not url:
        return None
    is_remote = url.startswith(("libsql://", "https://", "http://", "wss://", "ws://"))
    raw_conn = libsql.connect(database=url, auth_token=token) if token else libsql.connect(database=url)
    return LibsqlConnectionWrapper(raw_conn, is_remote=is_remote)


def get_sqlite_connection(local_db_path: str = "chatbot.db") -> Any:
    """Return a Turso connection if configured, otherwise a local sqlite3 connection."""
    turso_conn = connect_libsql_from_env()
    if turso_conn is not None:
        return turso_conn
    return sqlite3.connect(database=local_db_path, check_same_thread=False)


async def get_async_sqlite_connection(local_db_path: str = "chatbot.db") -> Any:
    """Return an async Turso connection if configured, otherwise an aiosqlite connection."""
    turso_conn = connect_libsql_from_env()
    if turso_conn is not None:
        return AsyncLibsqlConnection(turso_conn)
    return await aiosqlite.connect(database=local_db_path)
