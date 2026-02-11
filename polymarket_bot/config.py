import os

try:
    from dotenv import load_dotenv
    # Load environment variables from .env file if present
    load_dotenv()
except ImportError:
    pass

class Config:
    API_KEY = os.getenv("POLYMARKET_API_KEY")
    API_SECRET = os.getenv("POLYMARKET_API_SECRET")
    API_PASSPHRASE = os.getenv("POLYMARKET_API_PASSPHRASE")
    PRIVATE_KEY = os.getenv("PRIVATE_KEY")
    RPC_URL = os.getenv("RPC_URL", "https://polygon-rpc.com")

    INITIAL_BALANCE = float(os.getenv("INITIAL_BALANCE", "50.0"))
    SCAN_INTERVAL_MINUTES = int(os.getenv("SCAN_INTERVAL_MINUTES", "10"))
    DRY_RUN = os.getenv("DRY_RUN", "True").lower() == "true"

    # Polymarket CLOB API Host (Mainnet)
    HOST = "https://clob.polymarket.com"
    CHAIN_ID = 137  # Polygon Mainnet

    @staticmethod
    def validate():
        if not Config.PRIVATE_KEY:
            raise ValueError("PRIVATE_KEY is missing in environment variables.")
        if not Config.API_KEY or not Config.API_SECRET or not Config.API_PASSPHRASE:
            raise ValueError("Polymarket API credentials are missing.")
