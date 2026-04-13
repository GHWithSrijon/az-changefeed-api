from __future__ import annotations

from flask import Flask

from config import Config
from app.changefeed import ChangeFeedService
from app.routes import bp


def create_app(config: type = Config) -> Flask:
    app = Flask(__name__)

    # Load config attributes onto app.config
    for key in dir(config):
        if key.isupper():
            app.config[key] = getattr(config, key)

    # Instantiate and register the ChangeFeed service as an extension
    app.extensions["changefeed_service"] = ChangeFeedService(
        account_url=app.config["AZURE_STORAGE_ACCOUNT_URL"],
        tenant_id=app.config["AZURE_TENANT_ID"],
        client_id=app.config["AZURE_CLIENT_ID"],
        client_secret=app.config["AZURE_CLIENT_SECRET"],
    )

    app.register_blueprint(bp)

    return app
