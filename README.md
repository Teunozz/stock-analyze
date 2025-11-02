# Stock Analyzer

A command-line tool for analyzing stocks based on financial ratios. The tool calculates a score for each stock based on 16 different financial ratios, weighted according to different investment profiles (value, growth, dividend, balanced).

## Features

- **16 Financial Ratios**: Analyzes stocks using comprehensive fundamental metrics
- **4 Investment Profiles**: Value, Growth, Dividend, and Balanced strategies
- **Multiple Input Modes**:
  - Single or multiple tickers
  - Entire sectors (e.g., Healthcare, Technology)
  - Entire indices (S&P 500, Nasdaq-100)
  - Custom CSV files
- **Parallel Processing**: Fast data fetching using concurrent requests
- **Beautiful Terminal Output**: Rich, color-coded tables with scores and key metrics
- **No API Key Required**: Uses Yahoo Finance via yfinance library

## Financial Ratios

The tool analyzes the following 16 ratios:

### Valuation Ratios
- Price to Earnings (P/E)
- Forward P/E
- Price to Earnings Growth (PEG)
- Price to Book (P/B)
- Price to Sales (P/S)
- Enterprise Value to Revenue (EV/Revenue)
- Enterprise Value to EBITDA (EV/EBITDA)

### Dividend Ratios
- Dividend Yield
- Dividend Payout Ratio

### Profitability Ratios
- Return on Assets (ROA)
- Return on Equity (ROE)
- Profit Margin

### Liquidity Ratios
- Current Ratio
- Quick Ratio

### Leverage Ratios
- Debt to Equity
- Interest Coverage

### Efficiency Ratios
- Asset Turnover
- Inventory Turnover

## Installation

1. Clone or download this repository
2. Create a virtual environment and install dependencies:

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Usage

### Basic Commands

**Analyze a single stock:**
```bash
python main.py --ticker AAPL --profile value
```

**Analyze multiple stocks:**
```bash
python main.py --ticker AAPL MSFT GOOGL --profile growth
```

**Analyze a sector:**
```bash
python main.py --sector "Health Care" --profile dividend --top 10
```

**Analyze an entire index:**
```bash
python main.py --index SP500 --profile value --top 20
```

**Analyze stocks from a CSV file:**
```bash
python main.py --file my_stocks.csv --profile balanced
```

**Show detailed analysis:**
```bash
python main.py --ticker AAPL --profile value --verbose
```

### List Available Options

**List available scoring profiles:**
```bash
python main.py --list-profiles
```

**List available sectors:**
```bash
python main.py --list-sectors
```

### Command Line Arguments

```
Required (one of):
  --ticker, -t      One or more stock ticker symbols
  --sector, -s      Sector name (e.g., healthcare, technology)
  --index, -i       Index name (SP500, NASDAQ100)
  --file, -f        CSV file containing ticker symbols
  --list-profiles   List available scoring profiles
  --list-sectors    List available sectors

Optional:
  --profile, -p     Scoring profile: value, growth, dividend, balanced (default: balanced)
  --top, -n         Show only top N stocks
  --verbose, -v     Show detailed ratio information
  --workers, -w     Number of parallel workers (default: 10)
  --debug           Enable debug logging
```

## Investment Profiles

### Value Profile
Focuses on undervalued stocks with strong fundamentals. Prioritizes:
- Low valuation ratios (P/E, P/B, P/S)
- Strong financial health (debt-to-equity, interest coverage)
- Solid profitability metrics

### Growth Profile
Focuses on high-growth companies with strong momentum. Prioritizes:
- PEG ratio (growth relative to valuation)
- High profitability (ROE, ROA, profit margin)
- Efficient operations (asset turnover)

### Dividend Profile
Focuses on stable dividend-paying companies. Prioritizes:
- High dividend yield
- Sustainable payout ratio
- Strong financial stability (interest coverage, debt-to-equity)
- Good liquidity (current and quick ratios)

### Balanced Profile
Equal weighting across all factors for a well-rounded analysis.

## Scoring System

Each stock receives a score from 0-100 based on:
1. **Normalization**: Each ratio is scored 0-100 based on ideal ranges
2. **Weighting**: Scores are weighted by importance in the selected profile
3. **Aggregation**: Weighted average of all available ratios

The tool handles missing data gracefully and shows data coverage percentage for each stock.

## Output

### Summary View (Default)
Shows a table with:
- Rank
- Ticker
- Overall Score
- Key ratios (P/E, P/B, ROE, Dividend Yield, Debt/Equity)
- Data coverage percentage

### Verbose View (--verbose flag)
Shows detailed information for each stock:
- All 16 ratios with actual values
- Individual scores for each ratio
- Weight assigned to each ratio in the selected profile

## Supported Indices
- S&P 500 (SP500, S&P500, SPX)
- Nasdaq-100 (NASDAQ100, NDX, NASDAQ-100)

## CSV File Format

If using `--file`, the CSV should have a column containing ticker symbols. Supported column names:
- ticker
- symbol
- stock
- ticker_symbol

Example:
```csv
ticker,name
AAPL,Apple Inc.
MSFT,Microsoft Corporation
GOOGL,Alphabet Inc.
```

## Project Structure

```
stock-analyze/
├── main.py                      # CLI entry point
├── config/
│   └── scoring_profiles.py      # Investment profile definitions
├── data/
│   ├── fetcher.py              # yfinance data retrieval
│   └── scrapers.py             # Wikipedia index/sector scraping
├── scoring/
│   ├── calculator.py           # Ratio calculations
│   ├── scorer.py               # Weighted scoring logic
│   └── thresholds.py           # Ideal ranges per ratio
├── output/
│   └── display.py              # Terminal table formatting
└── requirements.txt            # Python dependencies
```

## Limitations

- Data quality depends on Yahoo Finance availability
- Some ratios may not be available for all stocks
- International stocks may have limited data
- PEG ratio has been intermittently unavailable from Yahoo Finance since June 2025
- Large index scans (500+ stocks) can take several minutes

## Future Enhancements

- Export results to CSV/JSON
- Historical score tracking
- Backtesting functionality
- Support for more indices (international markets)
- Custom scoring profile creation
- Caching for faster repeated queries
- Integration with additional data sources

## License

This project is provided as-is for educational and personal use.

## Contributing

Feel free to submit issues or pull requests for bug fixes and improvements.
