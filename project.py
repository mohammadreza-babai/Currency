
import csv
import json
import re
import requests

from datetime import datetime, date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

# ---------------------------------------------------------
# CONSTANTS
# ---------------------------------------------------------

API_URL = "https://api.frankfurter.app/latest"

DATA_DIR = Path(__file__).resolve().parent / "result-file"

DATA_DIR.mkdir(parents=True, exist_ok=True)

HISTORY_FILE = DATA_DIR / "history.json"
CACHE_FILE = DATA_DIR / "rate_cache.json"
FAVORITES_FILE = DATA_DIR / "favorites.json"
ALERTS_FILE = DATA_DIR / "alerts.json"

TIMEOUT = 10

SUPPORTED_CURRENCY_PATTERN = re.compile(r"^[A-Z]{3}$")


# ---------------------------------------------------------
# FILE MANAGEMENT
# ---------------------------------------------------------

def load_json(file_path, default=None):
    """Load JSON data from a file safely."""

    if default is None:
        default = []
    if not file_path.exists():
        return default.copy() if isinstance(default, (list, dict)) else default
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)
        if isinstance(default, list) and not isinstance(data, list):
            return []
        if isinstance(default, dict) and not isinstance(data, dict):
            return {}
        return data
    except (json.JSONDecodeError, OSError):
        return default.copy() if isinstance(default, (list, dict)) else default


def save_json(file_path, data):
    """Save data to a JSON file."""
    
    try:
        with open(file_path, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)
        return True
    except OSError:
        print(f"Could not save data to {file_path}.")
        return False


def load_history():
    """Load conversion history."""
    return load_json(HISTORY_FILE, [])


def save_history(history):
    """Save conversion history."""
    return save_json(HISTORY_FILE, history)

# ---------------------------------------------------------
# INPUT VALIDATION
# ---------------------------------------------------------

def validate_currency(currency):
    """Check whether a currency code has a valid format."""
    
    if not isinstance(currency, str):
        return False
    currency = currency.strip().upper()
    return bool(SUPPORTED_CURRENCY_PATTERN.fullmatch(currency))


def validate_amount(amount):
    """Validate and convert an amount to Decimal."""
    
    try:
        value = Decimal(str(amount))
        if not value.is_finite() or value <= 0:
            return None
        return value
    except (InvalidOperation, ValueError, TypeError):
        return None


def get_amount():
    """Get a valid positive amount from the user."""

    while True:
        amount = input("Enter your amount: ").strip()
        value = validate_amount(amount)
        if value is not None:
            return value
        print("Invalid amount. Enter a positive number.")


def get_currency(prompt):
    """Get a valid three-letter currency code."""

    while True:
        currency = input(prompt).strip().upper()
        if validate_currency(currency):
            return currency
        print("Invalid currency format. Example: USD, EUR, GBP.")

# ---------------------------------------------------------
# EXCHANGE RATE API
# ---------------------------------------------------------

def get_rate(from_currency, to_currency, target_date=None):
    """
    Retrieve an exchange rate from the Frankfurter API.
    If target_date is provided, retrieve the historical rate.
    The function returns Decimal or None.
    """

    from_currency = from_currency.strip().upper()
    to_currency = to_currency.strip().upper()
    if not validate_currency(from_currency):
        return None
    if not validate_currency(to_currency):
        return None
    if from_currency == to_currency:
        return Decimal("1")
    if target_date is not None:
        try:
            datetime.strptime(target_date, "%Y-%m-%d")
        except ValueError:
            return None
        endpoint = API_URL.rsplit("/", 1)[0] + "/" + target_date
    else:
        endpoint = API_URL
    try:
        response = requests.get(
            endpoint,
            params={
                "from": from_currency,
                "to": to_currency
            },
            timeout=TIMEOUT
        )
        response.raise_for_status()
        data = response.json()
        rate = Decimal(str(data["rates"][to_currency]))
        if not rate.is_finite() or rate <= 0:
            return None
        # Save the retrieved rate in cache.
        cache = load_json(CACHE_FILE, {})
        cache_key = f"{from_currency}_{to_currency}_{target_date or 'latest'}"
        cache[cache_key] = {
            "rate": str(rate),
            "date": data.get("date"),
            "cached_at": datetime.now().isoformat()
        }
        save_json(CACHE_FILE, cache)
        return rate
    except (
        requests.RequestException,
        KeyError,
        ValueError,
        TypeError,
        InvalidOperation
    ):
        return None


def get_cached_rate(from_currency, to_currency, target_date=None):
    """Retrieve the last saved exchange rate from cache."""

    cache = load_json(CACHE_FILE, {})
    cache_key = (
        f"{from_currency}_{to_currency}_{target_date or 'latest'}"
    )
    item = cache.get(cache_key)
    if not item:
        return None
    try:
        return Decimal(item["rate"])
    except (KeyError, InvalidOperation, TypeError):
        return None

# ---------------------------------------------------------
# CURRENCY CONVERSION
# ---------------------------------------------------------

def convert(amount, from_currency, to_currency, target_date=None):
    """Convert an amount using an exchange rate."""

    amount = validate_amount(amount)
    if amount is None:
        return None
    rate = get_rate(
        from_currency,
        to_currency,
        target_date
    )
    if rate is None:
        return None
    result = amount * rate
    return result.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )


def convert_multiple(amount, from_currency, target_currencies):
    """Convert one amount into multiple target currencies."""

    results = {}
    for currency in target_currencies:
        result = convert(
            amount,
            from_currency,
            currency
        )
        results[currency] = result
    return results

# ---------------------------------------------------------
# HISTORY MANAGEMENT
# ---------------------------------------------------------

def create_record(amount, from_currency, to_currency, result, rate,rate_date=None, offline=False):
    """Create a conversion history record."""

    return {
        "id": datetime.now().strftime("%Y%m%d%H%M%S%f"),
        "time": datetime.now().isoformat(),
        "amount": str(amount),
        "from": from_currency,
        "to": to_currency,
        "rate": str(rate),
        "result": str(result),
        "rate_date": rate_date,
        "offline": offline
    }


def add_history(record):
    """Add a conversion record to history."""

    history = load_history()
    history.append(record)
    return save_history(history)


def show_history(history):
    """Display conversion history."""

    if not history:
        print("\nNo conversion history found.")
        return
    print("\n" + "=" * 75)
    print("CONVERSION HISTORY")
    print("=" * 75)
    for item in history:
        print(
            f"\nID: {item.get('id', 'N/A')}"
            f"\nDate: {item.get('time', 'N/A')}"
            f"\nConversion: {item.get('amount')} "
            f"{item.get('from')} -> "
            f"{item.get('result')} {item.get('to')}"
            f"\nRate: {item.get('rate', 'N/A')}"
            f"\nRate date: {item.get('rate_date', 'N/A')}"
            f"\nOffline: {item.get('offline', False)}"
        )
        print("-" * 75)


def search_history(history, keyword):
    """Search history by currency code or transaction ID."""

    keyword = keyword.strip().upper()
    return [
        item for item in history
        if keyword in str(item.get("from", "")).upper()
        or keyword in str(item.get("to", "")).upper()
        or keyword in str(item.get("id", "")).upper()
    ]


def filter_history(history, currency=None, start_date=None, end_date=None):
    """Filter history by currency and date range."""

    filtered = []
    for item in history:
        if currency:
            if (
                item.get("from") != currency.upper()
                and item.get("to") != currency.upper()
            ):
                continue
        try:
            transaction_date = datetime.fromisoformat(
                item["time"]
            ).date()
        except (ValueError, KeyError, TypeError):
            continue
        if start_date and transaction_date < start_date:
            continue
        if end_date and transaction_date > end_date:
            continue
        filtered.append(item)
    return filtered


def sort_history(history, newest_first=True):
    """Sort history by transaction date."""

    return sorted(
        history,
        key=lambda item: item.get("time", ""),
        reverse=newest_first
    )


def delete_history_record(history, record_id):
    """Delete a history record using its ID."""

    updated_history = [
        item for item in history
        if item.get("id") != record_id
    ]
    if len(updated_history) == len(history):
        return False
    if save_history(updated_history):
        return True
    return False

# ---------------------------------------------------------
# HISTORICAL RATE ANALYSIS
# ---------------------------------------------------------

def calculate_rate_change(old_rate, new_rate):
    """Calculate absolute and percentage exchange rate changes."""

    old_rate = Decimal(str(old_rate))
    new_rate = Decimal(str(new_rate))
    if old_rate == 0:
        return None
    difference = new_rate - old_rate
    percentage = (
        difference / old_rate
    ) * Decimal("100")
    return {
        "difference": difference,
        "percentage": percentage
    }


def historical_analysis():
    """Compare exchange rates on two dates."""

    from_currency = get_currency("From currency: ")
    to_currency = get_currency("To currency: ")
    first_date = input(
        "Enter first date (YYYY-MM-DD): "
    ).strip()
    second_date = input(
        "Enter second date (YYYY-MM-DD): "
    ).strip()
    first_rate = get_rate(
        from_currency,
        to_currency,
        first_date
    )
    second_rate = get_rate(
        from_currency,
        to_currency,
        second_date
    )
    if first_rate is None or second_rate is None:
        print("Could not retrieve historical rates.")
        return
    analysis = calculate_rate_change(
        first_rate,
        second_rate
    )
    print("\n--- Historical Analysis ---")
    print(f"First rate: {first_rate} ({first_date})")
    print(f"Second rate: {second_rate} ({second_date})")
    print(
        f"Difference: {analysis['difference']}"
    )
    print(
        f"Percentage change: "
        f"{analysis['percentage']:.2f}%"
    )

# ---------------------------------------------------------
# CSV EXPORT
# ---------------------------------------------------------

def export_history_csv(history, output_file="conversion_history.csv"):
    """Export conversion history to CSV."""

    if not history:
        print("There is no history to export.")
        return False
    fields = [
        "id",
        "time",
        "amount",
        "from",
        "to",
        "rate",
        "result",
        "rate_date",
        "offline"
    ]
    try:
        with open(
            output_file,
            "w",
            newline="",
            encoding="utf-8-sig"
        ) as file:
            writer = csv.DictWriter(
                file,
                fieldnames=fields,
                extrasaction="ignore"
            )
            writer.writeheader()
            writer.writerows(history)
        print(f"History exported to {output_file}.")
        return True
    except OSError:
        print("Could not export history.")
        return False

# ---------------------------------------------------------
# ANALYTICS
# ---------------------------------------------------------

def calculate_statistics(history):
    """Calculate basic statistics from conversion history."""

    if not history:
        return None
    total = len(history)
    currencies = {}
    amounts = []
    for item in history:
        currency = item.get("from")
        currencies[currency] = currencies.get(currency, 0) + 1
        try:
            amounts.append(
                Decimal(item["amount"])
            )
        except (KeyError, InvalidOperation, TypeError):
            continue
    if not amounts:
        return None
    return {
        "total_conversions": total,
        "currencies": currencies,
        "average_amount": sum(amounts) / len(amounts),
        "largest_amount": max(amounts),
        "smallest_amount": min(amounts)
    }


def show_statistics():
    """Display conversion statistics."""

    history = load_history()
    statistics = calculate_statistics(history)
    if statistics is None:
        print("Not enough data for statistics.")
        return
    print("\n--- Conversion Statistics ---")
    print(
        f"Total conversions: "
        f"{statistics['total_conversions']}"
    )
    print(
        f"Average amount: "
        f"{statistics['average_amount']:.2f}"
    )
    print(
        f"Largest amount: "
        f"{statistics['largest_amount']}"
    )
    print(
        f"Smallest amount: "
        f"{statistics['smallest_amount']}"
    )
    print("\nMost used source currencies:")
    for currency, count in sorted(
        statistics["currencies"].items(),
        key=lambda item: item[1],
        reverse=True
    ):
        print(f"{currency}: {count} conversions")

# ---------------------------------------------------------
# FAVORITE CURRENCIES
# ---------------------------------------------------------

def load_favorites():
    """Load favorite currencies."""

    return load_json(FAVORITES_FILE, [])


def add_favorite(currency):
    """Add a currency to favorites."""

    currency = currency.upper()
    if not validate_currency(currency):
        return False
    favorites = load_favorites()
    if currency in favorites:
        print("This currency is already in favorites.")
        return False
    favorites.append(currency)
    return save_json(FAVORITES_FILE, favorites)


def show_favorites():
    """Display favorite currencies."""

    favorites = load_favorites()
    if not favorites:
        print("No favorite currencies yet.")
        return
    print("\nFavorite currencies:")
    for currency in favorites:
        print(f"- {currency}")

# ---------------------------------------------------------
# RATE ALERTS
# ---------------------------------------------------------

def load_alerts():
    """Load saved exchange rate alerts."""

    return load_json(ALERTS_FILE, [])


def add_alert():
    """Create an exchange rate alert."""

    from_currency = get_currency("From currency: ")
    to_currency = get_currency("To currency: ")
    try:
        target_rate = Decimal(
            input("Enter target exchange rate: ").strip()
        )
        if not target_rate.is_finite() or target_rate <= 0:
            raise ValueError
    except (InvalidOperation, ValueError):
        print("Invalid target rate.")
        return
    alerts = load_alerts()
    alerts.append({
        "id": datetime.now().strftime("%Y%m%d%H%M%S%f"),
        "from": from_currency,
        "to": to_currency,
        "target_rate": str(target_rate)
    })
    if save_json(ALERTS_FILE, alerts):
        print("Alert saved successfully.")


def check_alerts():
    """Check saved alerts against current exchange rates."""

    alerts = load_alerts()
    if not alerts:
        print("No alerts have been configured.")
        return
    print("\n--- Checking Rate Alerts ---")
    for alert in alerts:
        current_rate = get_rate(
            alert["from"],
            alert["to"]
        )
        if current_rate is None:
            print(
                f"Could not check alert for "
                f"{alert['from']}/{alert['to']}."
            )
            continue
        target = Decimal(alert["target_rate"])
        print(
            f"\n{alert['from']}/{alert['to']}"
            f"\nCurrent rate: {current_rate}"
            f"\nTarget rate: {target}"
        )
        if current_rate >= target:
            print("ALERT: Target rate reached or exceeded!")
        else:
            print("Target rate has not been reached yet.")

# ---------------------------------------------------------
# CONVERSION WORKFLOWS
# ---------------------------------------------------------

def convert_single_workflow():
    """Handle a single currency conversion."""

    amount = get_amount()
    from_currency = get_currency(
        "Enter source currency: "
    )
    to_currency = get_currency(
        "Enter target currency: "
    )
    result = convert(
        amount,
        from_currency,
        to_currency
    )
    offline = False
    rate = get_rate(from_currency, to_currency)
    if result is None or rate is None:
        print("API request failed. Trying cached rate...")
        rate = get_cached_rate(
            from_currency,
            to_currency
        )
        if rate is None:
            print("Conversion failed. No cached rate available.")
            return
        result = (
            amount * rate
        ).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )
        offline = True
    print("\n--- Conversion Result ---")
    print(
        f"{amount} {from_currency} = "
        f"{result} {to_currency}"
    )
    print(f"Rate: {rate}")
    if offline:
        print("Warning: This result uses a cached rate.")
    record = create_record(
        amount,
        from_currency,
        to_currency,
        result,
        rate,
        offline=offline
    )
    if add_history(record):
        print("Conversion saved to history.")


def convert_multiple_workflow():
    """Handle conversion into multiple currencies."""

    amount = get_amount()
    from_currency = get_currency(
        "Enter source currency: "
    )
    targets = []
    print("\nEnter target currencies.")
    print("Type DONE when you finish.")
    while True:
        currency = input(
            "Target currency: "
        ).strip().upper()
        if currency == "DONE":
            break
        if not validate_currency(currency):
            print("Invalid currency code.")
            continue
        if currency in targets:
            print("Currency already added.")
            continue
        targets.append(currency)
    if not targets:
        print("No target currencies selected.")
        return
    results = convert_multiple(
        amount,
        from_currency,
        targets
    )
    print("\n--- Multiple Currency Results ---")
    for currency, result in results.items():
        if result is None:
            print(f"{currency}: Conversion failed.")
            continue
        rate = get_rate(
            from_currency,
            currency
        )
        print(
            f"{amount} {from_currency} = "
            f"{result} {currency}"
        )
        if rate is not None:
            record = create_record(
                amount,
                from_currency,
                currency,
                result,
                rate
            )
            add_history(record)

# ---------------------------------------------------------
# HISTORY MENU
# ---------------------------------------------------------

def history_menu():
    """Display history management options."""

    while True:
        print("\n--- History Management ---")
        print("1. Show all history")
        print("2. Search history")
        print("3. Filter by currency")
        print("4. Sort history")
        print("5. Delete a record")
        print("6. Export history to CSV")
        print("7. Back")
        choice = input("Choose an option: ").strip()
        history = load_history()
        if choice == "1":
            show_history(history)
        elif choice == "2":
            keyword = input(
                "Enter currency or transaction ID: "
            )
            results = search_history(
                history,
                keyword
            )
            show_history(results)
        elif choice == "3":
            currency = get_currency(
                "Enter currency: "
            )
            results = filter_history(
                history,
                currency=currency
            )
            show_history(results)
        elif choice == "4":
            print("1. Newest first")
            print("2. Oldest first")
            order = input("Choose order: ").strip()
            results = sort_history(
                history,
                newest_first=(order == "1")
            )
            show_history(results)
        elif choice == "5":
            record_id = input(
                "Enter transaction ID: "
            ).strip()
            if delete_history_record(history, record_id):
                print("Record deleted.")
            else:
                print("Record not found or deletion failed.")
        elif choice == "6":
            export_history_csv(history)
        elif choice == "7":
            break
        else:
            print("Invalid option.")

# ---------------------------------------------------------
# MAIN MENU
# ---------------------------------------------------------

def main():
    """Run the CurrenSee application."""

    while True:
        print("\n" + "=" * 45)
        print("             CURRENSEE")
        print("=" * 45)
        print("1. Convert a single currency")
        print("2. Convert to multiple currencies")
        print("3. Historical rate analysis")
        print("4. History management")
        print("5. Conversion statistics")
        print("6. Add favorite currency")
        print("7. Show favorite currencies")
        print("8. Add exchange rate alert")
        print("9. Check exchange rate alerts")
        print("10. Exit")
        choice = input(
            "\nEnter your choice: "
        ).strip()
        if choice == "1":
            convert_single_workflow()
        elif choice == "2":
            convert_multiple_workflow()
        elif choice == "3":
            historical_analysis()
        elif choice == "4":
            history_menu()
        elif choice == "5":
            show_statistics()
        elif choice == "6":
            currency = get_currency(
                "Enter currency to add: "
            )
            if add_favorite(currency):
                print("Currency added to favorites.")
        elif choice == "7":
            show_favorites()
        elif choice == "8":
            add_alert()
        elif choice == "9":
            check_alerts()
        elif choice == "10":
            print("Thank you for using CurrenSee!")
            break
        else:
            print("Invalid option. Choose 1 to 10.")


if __name__ == "__main__":
    main()
