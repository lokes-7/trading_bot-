def validate_symbol(symbol: str) -> bool:
    if not symbol or not symbol.isalnum():
        return False
    return symbol.upper().endswith("USDT")

def validate_quantity(quantity: str) -> bool:
    try:
        val = float(quantity)
        return val > 0
    except ValueError:
        return False

def validate_price(price: str) -> bool:
    try:
        val = float(price)
        return val > 0
    except ValueError:
        return False
