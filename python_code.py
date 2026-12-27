
import argparse
import os
import sys
from dotenv import load_dotenv

from bot.client import (
    BinanceFuturesClient,
    BinanceAPIError,
    BinanceAuthError,
    BinanceNetworkError,
    BinanceClientError
)
from bot.logging_config import setup_logging, get_logger
from bot.orders import dispatch_order
from bot.validators import (
    validate_symbol,
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price,
    validate_stop_price
)

setup_logging(log_dir="logs")
logger = get_logger("cli")


def load_credentials():
    load_dotenv()

    api_key = os.getenv("BINANCE_API_KEY")
    api_secret = os.getenv("BINANCE_API_SECRET")

    if not api_key or not api_secret:
        print("API credentials are missing.")
        sys.exit(1)

    return api_key, api_secret


def build_parser():
    parser = argparse.ArgumentParser(description="Binance Futures Trading Bot")
    commands = parser.add_subparsers(dest="command", required=True)

    place = commands.add_parser("place")
    place.add_argument("--symbol", required=True)
    place.add_argument("--side", required=True, choices=["BUY", "SELL", "buy", "sell"])
    place.add_argument("--type", dest="order_type", required=True,
                       choices=["MARKET", "LIMIT", "STOP_MARKET", "STOP",
                                "market", "limit", "stop_market", "stop"])
    place.add_argument("--quantity", required=True)
    place.add_argument("--price")
    place.add_argument("--stop-price")
    place.add_argument("--tif", default="GTC", choices=["GTC", "IOC", "FOK"])

    commands.add_parser("account")
    commands.add_parser("ping")

    return parser


def place_order(args, client):
    symbol = validate_symbol(args.symbol)
    side = validate_side(args.side)
    order_type = validate_order_type(args.order_type)
    quantity = validate_quantity(args.quantity)
    price = validate_price(args.price, order_type)
    stop_price = validate_stop_price(args.stop_price, order_type)

    dispatch_order(
        client=client,
        symbol=symbol,
        side=side,
        order_type=order_type,
        quantity=quantity,
        price=price,
        stop_price=stop_price,
        time_in_force=args.tif
    )


def show_account(client):
    info = client.get_account_info()

    print("\nAccount Balances")

    for asset in info.get("assets", []):
        wallet = asset.get("walletBalance", "0")
        available = asset.get("availableBalance", "0")

        if float(wallet) > 0:
            print(asset.get("asset"), wallet, available)


def check_connection(client):
    if client.ping():
        print("API connection successful.")
    else:
        print("API connection failed.")
        sys.exit(1)


def main():
    parser = build_parser()
    args = parser.parse_args()

    api_key, api_secret = load_credentials()

    try:
        client = BinanceFuturesClient(api_key, api_secret)

        if args.command == "place":
            place_order(args, client)

        elif args.command == "account":
            show_account(client)

        elif args.command == "ping":
            check_connection(client)

    except ValueError as e:
        print("Invalid input:", e)
        sys.exit(1)

    except BinanceAuthError as e:
        logger.error("Authentication error: %s", e)
        print("Authentication error:", e)
        sys.exit(1)

    except BinanceAPIError as e:
        logger.error("API error: %s", e)
        print("Binance API error:", e)
        sys.exit(1)

    except BinanceNetworkError as e:
        logger.error("Network error: %s", e)
        print("Network error:", e)
        sys.exit(1)

    except BinanceClientError as e:
        logger.error("Client error: %s", e)
        print("Client error:", e)
        sys.exit(1)

    except KeyboardInterrupt:
        print("\nOperation cancelled.")
        sys.exit(0)


if __name__ == "__main__":
    main()
