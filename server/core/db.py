from motor import motor_asyncio
import logging
import asyncpg
import ujson

from server.core.settings import settings

__all__ = ['mongo', 'db']

logger = logging.getLogger(__name__)


class MongoProxy:
    db = None

    def __init__(self, url):
        self.url = url
        self.db_name = url.split('/')[-1]

    def initialize(self, loop):
        client = motor_asyncio.AsyncIOMotorClient(self.url, io_loop=loop)
        self.db = client[self.db_name]

    def __getattr__(self, item):
        return getattr(self.db, item)

    def __getitem__(self, item):
        return self.db[item]


class DBProxy:
    pool = None

    async def pool_connection_init(self, conn):
        await conn.set_type_codec(
            'jsonb', encoder=ujson.dumps, decoder=ujson.loads, schema='pg_catalog'
        )
        await conn.set_type_codec(
            'json', encoder=ujson.dumps, decoder=ujson.loads, schema='pg_catalog'
        )

    async def initialize(self, loop, min_size=2, max_size=10):
        cfg = settings["postgres"]
        self.pool = await asyncpg.create_pool(
            database=cfg["DB_DATABASE"],
            host=cfg["DB_HOST"],
            port=cfg["DB_PORT"],
            user=cfg["DB_USER"],
            password=cfg["DB_PASSWORD"],
            init=self.pool_connection_init,
            min_size=min_size,
            max_size=max_size,
            command_timeout=300,
            loop=loop,
        )
        logger.info("PostgreSQL pool initialized")

    async def execute(self, *args, **kwargs):
        async with self.pool.acquire() as db:
            return await db.execute(*args, **kwargs)

    async def fetch(self, *args, **kwargs):
        async with self.pool.acquire() as db:
            return await db.fetch(*args, **kwargs)

    async def fetchrow(self, *args, **kwargs):
        async with self.pool.acquire() as db:
            return await db.fetchrow(*args, **kwargs)

    async def executemany(self, *args, **kwargs):
        async with self.pool.acquire() as db:
            return await db.executemany(*args, **kwargs)

    async def fetchval(self, *args, **kwargs):
        async with self.pool.acquire() as db:
            return await db.fetchval(*args, **kwargs)


MONGO_HOST = settings["mongo"]["db_host"]
MONGO_PORT = settings["mongo"]["db_port"]
MONGO_DATABASE = settings["mongo"]["db_database"]

mongo = MongoProxy(f"mongodb://{MONGO_HOST}:{MONGO_PORT}/{MONGO_DATABASE}")
db = DBProxy()
