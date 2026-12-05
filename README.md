# CurrenSee — Currency Converter

CurrenSee is a command-line currency converter written in Python. It retrieves exchange rates from the [Frankfurter API](https://www.frankfurter.app/) and provides conversion, historical comparison, and local data-management features.

This project was developed as the final project for **CS50's Introduction to Programming with Python (CS50P)**.

## Features

- Convert an amount from one currency to another.
- Convert one amount into several target currencies.
- Retrieve current and historical exchange rates.
- Compare rates from two dates and calculate the absolute and percentage change.
- Save conversion records locally in JSON.
- Search, filter, sort, and delete conversion-history records.
- Export conversion history to CSV.
- View basic statistics about saved conversions.
- Save and display favorite currency codes.
- Create exchange-rate alerts and check them against current rates.
- Cache successfully retrieved rates and use a cached rate when the API is unavailable.
- Validate currency-code formats, positive amounts, dates, and saved alert data.

> Exchange-rate availability depends on the currencies and dates supported by the Frankfurter API. A cached rate may be older than the current market rate; the application labels conversions made with cached data as offline.

## Requirements

- Python 3.10 or newer
- An internet connection for live and historical exchange-rate requests

Python packages are listed in `requirements.txt`:

- `requests` — HTTP requests to the Frankfurter API
- `pytest` — running the test suite

The other imported modules (`csv`, `json`, `re`, `datetime`, `decimal`, and `pathlib`) are part of Python's standard library.

## Installation

1. Clone the repository:

   ```bash
   git clone <YOUR_GITHUB_REPOSITORY_URL>
   ```

2. Move into the project directory:

   ```bash
   cd CurrenSee
   ```

3. (Optional, but recommended) Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Linux/macOS
   ```

   On Windows, activate it with:

   ```powershell
   .venv\Scripts\activate
   ```

4. Install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

## Run the application

```bash
python project.py
```

Use the numbered menu in the terminal to select a feature. Enter currency codes as three-letter codes, such as `USD`, `EUR`, or `GBP`.

## Data files

The application creates and reads its local data files in the same directory as `project.py`:

- `history.json` — saved conversions
- `rate_cache.json` — cached exchange rates
- `favorites.json` — favorite currency codes
- `alerts.json` — saved exchange-rate alerts

These files are generated as the application is used; they do not need to be created manually.

## Run tests

Install the dependencies, then run:

```bash
python -m pytest -v
```

## API

CurrenSee uses the [Frankfurter API](https://www.frankfurter.app/) to retrieve exchange-rate data. The API does not require an API key.

## Video demonstration

[Add your project demonstration link here when it is available.](https://youtu.be/XhvYE8IpF78?si=Tlker_6cbr31raSN)

## Author

**Mohammadreza Babaei**
