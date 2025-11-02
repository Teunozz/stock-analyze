# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A command-line tool for scoring stocks based on 16 financial ratios, weighted by investment strategy (value/growth/dividend/balanced). Uses Yahoo Finance data via yfinance (no API key required) and can analyze individual stocks, sectors, or entire indices.

## Development Setup

```bash
# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Running the Tool

```bash
# Basic usage
python main.py --ticker AAPL --profile value

# Analyze sector (requires Wikipedia scraping)
python main.py --sector "Health Care" --profile dividend --top 10

# Analyze index
python main.py --index SP500 --profile value --top 20

# List available options
python main.py --list-profiles
python main.py --list-sectors

# Debug mode
python main.py --ticker AAPL --debug
```

## Architecture & Data Flow

### Three-Stage Pipeline

1. **Data Fetching** (`data/fetcher.py`)
   - Fetches stock data from yfinance (ticker.info, balance_sheet, income_stmt)
   - Extracts 13 ratios directly from ticker.info
   - Returns raw financial statement data for calculated ratios
   - Implements in-memory caching to avoid duplicate fetches

2. **Ratio Calculation** (`scoring/calculator.py`)
   - Calculates 3 missing ratios from financial statements:
     - Interest Coverage = EBIT / Interest Expense
     - Asset Turnover = Revenue / Total Assets
     - Inventory Turnover = COGS / Inventory
   - Combines all 16 ratios into unified dictionary
   - Validates data coverage (min 50% threshold)

3. **Scoring** (`scoring/scorer.py`)
   - Normalizes each ratio to 0-100 using thresholds (`scoring/thresholds.py`)
   - Applies profile-specific weights (`config/scoring_profiles.py`)
   - Returns weighted average as overall score

### Scoring System Details

**Normalization** (`scoring/thresholds.py`):
- Each ratio has `ideal_low`, `ideal_high`, and `better` direction
- Three scoring patterns:
  - `better='lower'`: Valuation ratios (P/E, P/B, etc.) - lower is better
  - `better='higher'`: Profitability/efficiency (ROE, ROA, etc.) - higher is better
  - `better='middle'`: Liquidity/payout ratios - goldilocks zone scoring

**Weighting** (`config/scoring_profiles.py`):
- Weights are 0-10 scale per ratio per profile
- Value profile: Emphasizes low valuation + financial health
- Growth profile: Emphasizes PEG, ROE, efficiency
- Dividend profile: Emphasizes yield, payout sustainability, interest coverage
- Balanced profile: Even weighting across all ratios

### Parallel Processing

Main.py uses ThreadPoolExecutor (default 10 workers) to fetch stocks concurrently:
- Each worker fetches one stock independently
- Progress updates every 10 stocks
- Failed fetches return None and are filtered out
- Results are sorted by score after all fetches complete

## Key Implementation Details

### Wikipedia Scraping
`data/scrapers.py` uses pandas.read_html() with User-Agent headers to avoid 403 errors:
- S&P 500: Parses List_of_S&P_500_companies table
- Nasdaq-100: Searches for table with 'Ticker' column
- Sector filtering: Case-insensitive partial match on GICS Sector column

### CSV Input Support
`data/scrapers.py` TickerListReader tries multiple column name variants:
- Primary: 'ticker'
- Fallbacks: 'symbol', 'stock', 'ticker_symbol'
- All comparisons are case-insensitive

### Handling Missing Data
- Ratios are Optional[float] throughout the codebase
- Scoring skips None values and adjusts weight_sum accordingly
- Display shows "N/A" for missing ratios in verbose mode
- Coverage percentage shown in results (available_ratios / total_ratios)

### Known Data Issues
- PEG ratio often returns None from Yahoo Finance (issue since June 2025)
- Interest expense may be negative in income statements (use absolute value)
- Some stocks lack inventory (services/tech) - inventory_turnover will be None

## Adding New Features

### Adding a New Ratio
1. Add yfinance field mapping in `data/fetcher.py` _extract_ratios()
2. If calculated: Add formula to `scoring/calculator.py`
3. Add threshold definition to `scoring/thresholds.py` THRESHOLDS dict
4. Add weights to all 4 profiles in `config/scoring_profiles.py`
5. Update README.md ratio count and list

### Adding a New Profile
1. Add profile dict to `config/scoring_profiles.py` PROFILES
2. Define weights (0-10) for all 16 ratios
3. Choose descriptive name and description

### Adding a New Index
1. Add scraper method to `data/scrapers.py` IndexScraper
2. Add index name variants to get_index_tickers() if-elif chain
3. Use pandas.read_html() with User-Agent headers
4. Return DataFrame with 'Ticker' column (or rename to 'Ticker')

## Output Display

`output/display.py` uses rich library for terminal formatting:
- Summary table: Shows rank, ticker, score, 5 key ratios, coverage
- Verbose mode: Individual tables per stock with all 16 ratios, scores, weights
- Color coding: Green (>=75), Yellow (50-74), Red (<50)
- Percentages formatted with 2 decimals, ratios with 2 decimals

## Testing Approach

Manual testing workflow:
```bash
# Single stock test
python main.py --ticker AAPL --profile value

# Multi-stock comparison
python main.py --ticker AAPL MSFT JNJ KO --profile growth --top 3

# Verbose output check
python main.py --ticker JNJ --profile dividend --verbose

# Sector scraping test
python main.py --sector technology --profile growth --top 5

# Large-scale test (use timeout for CI)
timeout 30 python main.py --index SP500 --profile value --top 10
```

No automated test suite currently exists.
