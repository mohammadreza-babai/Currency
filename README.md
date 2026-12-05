# CurrenSee — Currency Converter

CurrenSee is a feature-rich command-line currency converter built with Python. It uses the [Frankfurter API](https://www.frankfurter.app/) to retrieve exchange rates and provides currency conversion, historical rate comparison, and local data management.

This project was developed as the final project for **CS50's Introduction to Programming with Python (CS50P)**.

## Features

- Convert an amount from one currency to another.
- Convert one amount into multiple target currencies.
- Retrieve current and historical exchange rates.
- Compare exchange rates between two dates and calculate absolute and percentage changes.
- Save conversion records locally in JSON.
- Search, filter, sort, and delete conversion-history records.
- Export conversion history to CSV.
- View basic statistics about saved conversions.
- Add and manage favorite currencies.
- Create exchange-rate alerts and check whether target rates have been reached.
- Cache successfully retrieved rates and use cached rates when the API is unavailable.
- Validate currency codes, positive amounts, dates, and saved alert data.

> Exchange-rate availability depends on the currencies and dates supported by the Frankfurter API. Cached rates may be older than current rates. The application identifies conversions made using cached data as offline conversions.

## Requirements

- Python 3.10 or newer
- An internet connection for live and historical exchange-rate requests

Dependencies are listed in `requirements.txt`:

- `requests` — HTTP requests to the Frankfurter API
- `pytest` — running the test suite

Other imported modules, including `csv`, `json`, `re`, `datetime`, `decimal`, and `pathlib`, are part of Python's standard library.

## Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/mohammadreza-babai/Currency.git
   ```

2. Navigate to the project directory:

   ```bash
   cd Currency
   ```

3. Create and activate a virtual environment (recommended):

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

   On Windows:

   ```powershell
   .venv\Scripts\activate
   ```

4. Install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

## Run the Application

```bash
python project.py
```

Use the numbered menu in the terminal to select a feature. Enter currency codes as three-letter ISO currency codes, such as `USD`, `EUR`, or `GBP`.

## Data Storage

CurrenSee stores its local application data in the `result-file/` directory.

| File | Description |
|---|---|
| `history.json` | Saved currency conversions |
| `rate_cache.json` | Cached exchange rates |
| `favorites.json` | Favorite currency codes |
| `alerts.json` | Saved exchange-rate alerts |
| `conversion_history.csv` | Exported conversion history |

These files are generated and managed locally as the application is used. They are not included in the GitHub repository.

## Run Tests

Install the dependencies and execute:

```bash
python -m pytest -v
```

## API

CurrenSee uses the [Frankfurter API](https://www.frankfurter.app/) to retrieve exchange-rate information. No API key is required.

## Video Demonstration

[Watch the CurrenSee project demonstration on YouTube](https://youtu.be/XhvYE8IpF78)

## Author

**Mohammadreza Babaei**

GitHub: [@mohammadreza-babai](https://github.com/mohammadreza-babai)