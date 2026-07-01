import os
import sys
import questionary
from bot.logging_config import setup_logging
from bot.client import BinanceFuturesClient
from bot.validators import validate_symbol, validate_quantity, validate_price

API_KEY = os.getenv("BINANCE_NET_KEY")
API_SECRET = os.getenv("BINANCE_NET_SECRET")

# Force keys into the environment for Spyder execution
os.environ["BINANCE_NET_KEY"] = "nthXyCPiabbZFngOJG4Xf9HLuO7WUh9G4C0FNXbdiCtwvub54SQTrzJDHaRy4pFG"
os.environ["BINANCE_NET_SECRET"] = "lrSe7ezjDEuADjVDBRYvuN5PfcSQVBc0N7MOGj2IUlnqxs9dqgkuN6Btfy2WVThZ"

def main():
    setup_logging()
    print("\n=== Binance Futures Testnet Trading Engine ===\n")
    
    if not API_KEY or not API_SECRET:
        print("[ERROR] Please export BINANCE_NET_KEY and BINANCE_NET_SECRET to your environment.")
        sys.exit(1)

    client = BinanceFuturesClient(api_key=API_KEY, api_secret=API_SECRET)

    symbol = questionary.text(
        "Enter Symbol (e.g. BTCUSDT):",
        validate=lambda text: True if validate_symbol(text) else "Invalid USDT pair format"
    ).ask()

    side = questionary.select(
        "Select Side:",
        choices=["BUY", "SELL"]
    ).ask()

    order_type = questionary.select(
        "Select Order Type:",
        choices=["MARKET", "LIMIT"]
    ).ask()

    quantity = questionary.text(
        "Enter Quantity:",
        validate=lambda text: True if validate_quantity(text) else "Quantity must be a positive number"
    ).ask()

    price = None
    if order_type == "LIMIT":
        price = questionary.text(
            "Enter Limit Price:",
            validate=lambda text: True if validate_price(text) else "Price must be a positive number"
        ).ask()

    print("\n--- Order Summary ---")
    print(f"Symbol:    {symbol.upper()}")
    print(f"Side:      {side}")
    print(f"Type:      {order_type}")
    print(f"Quantity:  {quantity}")
    if price:
        print(f"Price:     {price}")
    print("---------------------\n")

    confirm = questionary.confirm("Execute order on Testnet?").ask()

    if not confirm:
        print("Execution cancelled.")
        sys.exit(0)

    success, result = client.place_order(
        symbol=symbol,
        side=side,
        order_type=order_type,
        quantity=float(quantity),
        price=float(price) if price else None
    )

    print("\n=== Execution Response ===")
    if success:
        print(f"Status:       SUCCESS ✅")
        print(f"Order ID:     {result.get('orderId')}")
        print(f"Status Msg:   {result.get('status')}")
        print(f"Avg Price:    {result.get('avgPrice', 'N/A')}")
        print(f"Executed Qty: {result.get('executedQty')}")
    else:
        print(f"Status:       FAILED ❌")
        print(f"Error Message: {result.get('msg', 'Unknown Error occurred')}")
    print("==========================\n")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nExiting program.")
