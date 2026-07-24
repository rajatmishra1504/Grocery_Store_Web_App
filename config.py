class Config(object):
    DEBUG = False
    TESTING = False


class DevelopmentConfig(Config):
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///l.sqlite3'

    # Use in-process cache in development to avoid requiring a running Redis server.
    CACHE_TYPE = "SimpleCache"