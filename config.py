import os


class Config:
    # Service Principal credentials
    AZURE_TENANT_ID: str = os.environ["AZURE_TENANT_ID"]
    AZURE_CLIENT_ID: str = os.environ["AZURE_CLIENT_ID"]
    AZURE_CLIENT_SECRET: str = os.environ["AZURE_CLIENT_SECRET"]

    # Storage account — use the private endpoint hostname if available,
    # otherwise construct from account name.
    AZURE_STORAGE_ACCOUNT_URL: str = os.environ.get(
        "AZURE_STORAGE_ACCOUNT_URL",
        f"https://{os.environ.get('AZURE_STORAGE_ACCOUNT_NAME', '')}.blob.core.windows.net",
    )

    # Default page size for /events pagination (can be overridden per-request)
    DEFAULT_PAGE_LIMIT: int = int(os.environ.get("DEFAULT_PAGE_LIMIT", "100"))
    MAX_PAGE_LIMIT: int = int(os.environ.get("MAX_PAGE_LIMIT", "1000"))
