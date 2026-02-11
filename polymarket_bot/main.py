import time
import logging
import sys

# Try to import schedule, fallback to simple loop if missing
try:
    import schedule
    SCHEDULE_INSTALLED = True
except ImportError:
    SCHEDULE_INSTALLED = False

# Try to import Web3 and ClobClient, but handle missing dependencies for Dry Run
try:
    from web3 import Web3
    from py_clob_client.client import ClobClient
    from py_clob_client.clob_types import ApiCreds, OrderArgs, OrderType
    from py_clob_client.exceptions import PolyApiException
    DEPENDENCIES_INSTALLED = True
except ImportError as e:
    print(f"Warning: Dependencies missing ({e}). Running in mocked DRY RUN mode only.")
    DEPENDENCIES_INSTALLED = False
    # Mock classes to prevent NameErrors
    Web3 = None
    ClobClient = None
    ApiCreds = None

from config import Config
from strategy import Strategy
from utils import logger

class PolymarketBot:
    def __init__(self):
        self.strategy = Strategy()
        self.balance = Config.INITIAL_BALANCE
        self.active_positions = []
        self.is_alive = True
        self.client = None
        self.w3 = None

        # Initialize Web3
        if DEPENDENCIES_INSTALLED and Config.RPC_URL:
            try:
                self.w3 = Web3(Web3.HTTPProvider(Config.RPC_URL))
            except Exception as e:
                logger.error(f"Failed to connect to RPC: {e}")

        # Initialize CLOB Client
        if DEPENDENCIES_INSTALLED and not Config.DRY_RUN:
            try:
                self.client = ClobClient(
                    host=Config.HOST,
                    key=Config.PRIVATE_KEY,
                    chain_id=Config.CHAIN_ID,
                    creds=ApiCreds(
                        api_key=Config.API_KEY,
                        api_secret=Config.API_SECRET,
                        api_passphrase=Config.API_PASSPHRASE
                    )
                )
                logger.info("Connected to Polymarket CLOB API.")
            except Exception as e:
                logger.critical(f"Failed to initialize CLOB client: {e}")
                self.is_alive = False
        else:
            logger.info("Running in DRY RUN / MOCK mode. No real trades will be executed.")

    def check_balance(self):
        """
        Updates the internal balance tracker.
        """
        # In a real scenario, fetch from chain:
        # if self.w3:
        #     usdc_contract = ...
        #     balance = usdc_contract.functions.balanceOf(my_address).call()

        logger.info(f"Current Risk Capital: ${self.balance:.2f}")
        if self.balance <= 0:
            logger.critical("Balance depleted. Bot is shutting down.")
            self.is_alive = False

    def scan_markets(self):
        """
        Fetches active markets and analyzes them for opportunities.
        """
        if not self.is_alive:
            return

        logger.info("Scanning markets...")

        try:
            markets = []

            # Fetch markets from API if client is active
            if self.client:
                try:
                    # Fetch active markets. Note: The actual method signature may vary by version.
                    # Commonly: get_markets(next_cursor="") or similar.
                    # We assume it returns a list of market objects/dicts.
                    raw_markets = self.client.get_markets()
                    if raw_markets and isinstance(raw_markets, list):
                        markets = raw_markets
                        logger.info(f"Fetched {len(markets)} markets from API.")
                except Exception as e:
                    logger.error(f"Failed to fetch markets from API: {e}")

            # Mock markets for demonstration/dry run if no client or client returns nothing
            if not markets:
                if Config.DRY_RUN:
                    logger.info("Using mock market data for demonstration.")
                    markets = [
                        {"id": "0x123", "question": "Will BTC hit 100k in 2024?", "outcomes": ["Yes", "No"], "outcome_prices": [0.45, 0.55]},
                        {"id": "0x456", "question": "Will ETH hit 5k in Q2?", "outcomes": ["Yes", "No"], "outcome_prices": [0.30, 0.70]},
                        {"id": "0x789", "question": "Will outcome X happen?", "outcomes": ["Yes", "No"], "outcome_prices": [0.80, 0.20]},
                    ]
                else:
                    logger.warning("No markets found and DRY_RUN is False. Nothing to analyze.")

            for market in markets:
                self.analyze_market(market)

        except Exception as e:
            logger.error(f"Error scanning markets: {e}")

    def analyze_market(self, market):
        """
        Analyzes a single market and executes trades if opportunities are found.
        """
        question = market.get("question", "Unknown")
        prices = market.get("outcome_prices", [])

        for i, price in enumerate(prices):
            # Calculate Fair Value
            fair_prob = self.strategy.calculate_fair_value({"price": price, "question": question})

            # Identify opportunity: If Fair Value > Market Price + Margin
            margin = 0.05 # 5% margin of safety

            # Example logic: if we think probability is higher than price implies
            if fair_prob > price + margin:
                logger.info(f"Opportunity found in '{question}' (Outcome {i}): Price {price:.2f}, Fair Value {fair_prob:.2f}")

                # Calculate Position Size (Kelly)
                odds = 1.0 / price if price > 0 else 0
                stake_fraction = self.strategy.kelly_criterion(fair_prob, odds)

                if stake_fraction > 0:
                    amount_to_bet = self.balance * stake_fraction
                    self.execute_trade(market, i, amount_to_bet, price)

    def execute_trade(self, market, outcome_index, amount, price):
        """
        Executes a trade (or logs it in dry run).
        """
        cost = amount

        if cost > self.balance:
            logger.warning("Insufficient funds for trade.")
            return

        if amount < 1.0: # Minimum bet size check example
            return

        logger.info(f"Executing BUY: ${amount:.2f} on '{market['question']}' Outcome {outcome_index} @ {price}")

        if self.client and not Config.DRY_RUN:
            try:
                # Create and sign order
                # This requires `py-clob-client` > 0.19.0 logic.
                # Example:
                # order_args = OrderArgs(
                #     price=price,
                #     size=amount/price,
                #     side=OrderType.BUY,
                #     token_id=market.get("token_id")
                # )
                # signed_order = self.client.create_order(order_args)
                # resp = self.client.post_order(signed_order)
                logger.info("Order creation logic would run here. (Uncomment and adjust for specific SDK version)")
            except Exception as e:
                logger.error(f"Trade execution failed: {e}")
                return

        # Deduct balance (simulation)
        self.balance -= cost
        # Add to active positions (simulation)
        self.active_positions.append({
            "market": market['question'],
            "outcome": outcome_index,
            "amount": amount,
            "entry_price": price,
            "timestamp": time.time()
        })

        logger.info(f"Trade placed. New Balance: ${self.balance:.2f}")

    def run(self):
        """
        Main loop for the bot.
        """
        logger.info("Bot started. Press Ctrl+C to stop.")
        self.check_balance()

        # Run immediately once
        self.scan_markets()

        if SCHEDULE_INSTALLED:
            # Schedule the scan
            schedule.every(Config.SCAN_INTERVAL_MINUTES).minutes.do(self.scan_markets)

            while self.is_alive:
                try:
                    schedule.run_pending()
                    time.sleep(1)
                except KeyboardInterrupt:
                    logger.info("Bot stopped by user.")
                    break
                except Exception as e:
                    logger.error(f"Unexpected error in main loop: {e}")
                    time.sleep(60)
        else:
            logger.warning("Schedule module not found. Using simple loop fallback.")
            while self.is_alive:
                try:
                    time.sleep(Config.SCAN_INTERVAL_MINUTES * 60)
                    self.scan_markets()
                except KeyboardInterrupt:
                    logger.info("Bot stopped by user.")
                    break
                except Exception as e:
                    logger.error(f"Unexpected error in main loop: {e}")
                    time.sleep(60)

if __name__ == "__main__":
    bot = PolymarketBot()
    bot.run()
