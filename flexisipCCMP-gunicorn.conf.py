# File to configure the service that run 

# To configure service : https://docs.gunicorn.org/en/latest/settings.html#settings

### --- GENERAL

# proc_name = "<process naming>"
proc_name = "gunicorn process for flexisip-ccmp"


# --- SERVER SOCKET : https://docs.gunicorn.org/en/latest/settings.html#server-socket
# bind = "<ip>:<port>"
bind = ["[::]:3333"]

# workers : The number of worker processes for handling requests
# possible to use calc like `workers = multiprocessing.cpu_count() * 2 + 1`
# Do not use multiple workers if auth_type=digest
workers = 1

# worker_class : The type of workers to use
worker_class = "uvicorn.workers.UvicornWorker"

# --- SSL : https://docs.gunicorn.org/en/latest/settings.html#ssl
keyfile = None

certfile = None
