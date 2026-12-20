"""Start the service for local development: ``python -m vora_aip``."""

from functools import partial

import uvicorn

from vora_aip.config import LOCAL_ENV_FILE
from vora_aip.web.app import create_app_from_environment

if __name__ == "__main__":
    uvicorn.run(
        # The server sets up its own logging first, so the application is created after that.
        partial(create_app_from_environment, LOCAL_ENV_FILE),
        factory=True,
        host="127.0.0.1",  # this machine only
        port=8000,
        # Uvicorn trusts forwarded addresses from this machine by default. The limits on sign-in
        # count the address of the connection itself, until a proxy is chosen.
        proxy_headers=False,
    )
