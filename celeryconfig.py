from pytz import timezone




broker_url = "memory://"
result_backend = "cache+memory://"
timezone = "Asia/kolkata"
broker_connection_retry_on_startup=True
task_always_eager = True
task_eager_propagates = True
task_store_eager_result = True