
from .common.helpers.performance import ppv2, ppv2_native
from .common.helpers.beatmaps import BeatmapResources
from .common.helpers.filter import ChatFilter
from .common.cache.events import EventQueue
from .common.database import Postgres
from .common.storage import Storage
from .common.config import Config

from redis.asyncio import BlockingConnectionPool as AsyncBlockingConnectionPool
from redis.asyncio import Redis as RedisAsync
from redis import BlockingConnectionPool, Redis
from discord.ext.commands import Bot
from requests import Session
from typing import Optional

import logging

config = Config()
database = Postgres(config)

redis = Redis(
    connection_pool=BlockingConnectionPool(
        host=config.REDIS_HOST,
        port=config.REDIS_PORT,
        password=config.REDIS_PASS,
        max_connections=config.REDIS_POOL_SIZE,
        timeout=config.REDIS_POOL_TIMEOUT
    )
)
redis_async = RedisAsync(
    connection_pool=AsyncBlockingConnectionPool(
        host=config.REDIS_HOST,
        port=config.REDIS_PORT,
        password=config.REDIS_PASS,
        max_connections=config.REDIS_POOL_SIZE,
        timeout=config.REDIS_POOL_TIMEOUT
    )
)
events = EventQueue(
    name='bancho:events',
    connection=redis
)
storage = Storage(config, redis)
beatmaps = BeatmapResources(storage, redis)

logger = logging.getLogger('banchobot')
bot: Optional[Bot] = None

filters = ChatFilter()
requests = Session()
requests.headers = {
    'User-Agent': f'osuTitanic/banchobot ({config.DOMAIN_NAME})'
}

# Initialize ppv2 calculator
instance = ppv2_native.NativePerformanceCalculator(beatmaps)
ppv2.initialize_calculator(instance)
