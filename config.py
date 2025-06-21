class Config(object):
    DEBUG = False
    TESTING = False


class DevelopmentConfig(Config):
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///l.sqlite3'

    CACHE_TYPE = "RedisCache"
    CACHE_REDIS_HOST =  "localhost"
    CACHE_REDIS_PORT = 6379
    CACHE_REDIS_DB = 3