#!/usr/bin/env python3
"""
Stock Analyzer - A command-line tool for analyzing stocks based on financial ratios.
"""

import argparse
import logging
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Dict

from data.fetcher import StockDataFetcher
from data.scrapers import IndexScraper, TickerListReader
from scoring.calculator import RatioCalculator
from scoring.scorer import StockScorer
from output.display import ResultsDisplay

# Set up logging
logging.basicConfig(
    level=logging.WARNING,
    format='%(levelname)s: %(message)s'
)
logger = logging.getLogger(__name__)


def fetch_and_process_stock(ticker: str, fetcher: StockDataFetcher) -> Dict:
    """
    Fetch stock data and calculate all ratios.

    Args:
        ticker: Stock ticker symbol
        fetcher: StockDataFetcher instance

    Returns:
        Dictionary with ticker and ratios
    """
    try:
        # Fetch data
        data = fetcher.fetch_stock_data(ticker)
        if data is None:
            logger.warning(f"Could not fetch data for {ticker}")
            return None

        # Get direct ratios
        direct_ratios = data['ratios']

        # Get financial statement data and calculate missing ratios
        financial_data = fetcher.get_financial_statement_data(data)
        calculated_ratios = RatioCalculator.calculate_missing_ratios(financial_data)

        # Combine all ratios
        all_ratios = RatioCalculator.get_all_ratios(direct_ratios, calculated_ratios)

        # Check if we have sufficient data
        if not RatioCalculator.is_sufficient_data(all_ratios, min_coverage=0.5):
            logger.warning(f"Insufficient data for {ticker} (coverage < 50%)")
            # Still return it, but the scorer will handle it

        return {
            'ticker': ticker,
            'ratios': all_ratios
        }

    except Exception as e:
        logger.error(f"Error processing {ticker}: {str(e)}")
        return None


def analyze_stocks(tickers: List[str],
                  profile: str,
                  top_n: int = None,
                  verbose: bool = False,
                  max_workers: int = 10,
                  output: str = None,
                  output_format: str = None):
    """
    Analyze multiple stocks and display results.

    Args:
        tickers: List of ticker symbols
        profile: Scoring profile to use
        top_n: Number of top stocks to show
        verbose: Show detailed information
        max_workers: Maximum number of parallel workers
        output: File path for CSV/JSON export (None to skip export)
        output_format: Export format ('csv' or 'json', None to infer from extension)
    """
    if not tickers:
        ResultsDisplay.display_error("No tickers to analyze")
        return

    ResultsDisplay.display_progress(f"Analyzing {len(tickers)} stocks...")

    # Fetch and process stocks in parallel
    fetcher = StockDataFetcher()
    stocks_data = []

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Submit all tasks
        future_to_ticker = {
            executor.submit(fetch_and_process_stock, ticker, fetcher): ticker
            for ticker in tickers
        }

        # Collect results as they complete
        completed = 0
        for future in as_completed(future_to_ticker):
            completed += 1
            if completed % 10 == 0:
                ResultsDisplay.display_progress(f"Progress: {completed}/{len(tickers)} stocks processed")

            result = future.result()
            if result:
                stocks_data.append(result)

    ResultsDisplay.display_success(f"Successfully processed {len(stocks_data)} stocks")

    if not stocks_data:
        ResultsDisplay.display_error("No valid stock data retrieved")
        return

    # Score stocks
    ResultsDisplay.display_progress("Calculating scores...")
    scorer = StockScorer(profile=profile)
    scored_stocks = scorer.score_multiple_stocks(stocks_data)

    # Display results
    ResultsDisplay.display_scores(scored_stocks, profile, top_n, verbose)

    # Export results if requested
    if output:
        display_stocks = scored_stocks[:top_n] if top_n else scored_stocks
        ResultsDisplay.export_results(display_stocks, profile, output, output_format)


def main():
    parser = argparse.ArgumentParser(
        description='Analyze stocks based on financial ratios',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Analyze a single stock
  python main.py --ticker AAPL --profile value

  # Analyze multiple stocks
  python main.py --ticker AAPL MSFT GOOGL --profile growth

  # Analyze a sector
  python main.py --sector healthcare --profile dividend --top 10

  # Analyze an index
  python main.py --index SP500 --profile value --top 20

  # Analyze stocks from a CSV file
  python main.py --file my_stocks.csv --profile balanced

  # Show detailed analysis
  python main.py --ticker AAPL --profile value --verbose

  # List available profiles
  python main.py --list-profiles

  # List available sectors
  python main.py --list-sectors
        """
    )

    # Input modes (mutually exclusive)
    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument('--ticker', '-t', nargs='+', help='One or more stock ticker symbols')
    input_group.add_argument('--sector', '-s', help='Sector name (e.g., healthcare, technology)')
    input_group.add_argument('--index', '-i', help='Index name (SP500, NASDAQ100)')
    input_group.add_argument('--file', '-f', help='CSV file containing ticker symbols')
    input_group.add_argument('--list-profiles', action='store_true', help='List available scoring profiles')
    input_group.add_argument('--list-sectors', action='store_true', help='List available sectors')

    # Scoring options
    parser.add_argument('--profile', '-p',
                       choices=['value', 'growth', 'dividend', 'balanced'],
                       default='balanced',
                       help='Scoring profile (default: balanced)')

    # Output options
    parser.add_argument('--top', '-n', type=int, help='Show only top N stocks')
    parser.add_argument('--verbose', '-v', action='store_true', help='Show detailed ratio information')

    # Export options
    parser.add_argument('--output', '-o', help='Export results to file (CSV or JSON)')
    parser.add_argument('--format', dest='output_format',
                       choices=['csv', 'json'],
                       help='Output format (default: inferred from file extension)')

    # Other options
    parser.add_argument('--workers', '-w', type=int, default=10,
                       help='Number of parallel workers (default: 10)')
    parser.add_argument('--debug', action='store_true', help='Enable debug logging')

    args = parser.parse_args()

    # Set logging level
    if args.debug:
        logging.getLogger().setLevel(logging.DEBUG)
        logger.debug("Debug mode enabled")

    # Handle list commands
    if args.list_profiles:
        ResultsDisplay.list_profiles()
        return

    if args.list_sectors:
        ResultsDisplay.list_sectors()
        return

    # Get tickers based on input mode
    tickers = None

    if args.ticker:
        tickers = args.ticker

    elif args.sector:
        ResultsDisplay.display_progress(f"Fetching tickers for sector: {args.sector}")
        tickers = IndexScraper.get_sector_tickers(args.sector)
        if tickers:
            ResultsDisplay.display_success(f"Found {len(tickers)} stocks in sector '{args.sector}'")

    elif args.index:
        ResultsDisplay.display_progress(f"Fetching tickers for index: {args.index}")
        tickers = IndexScraper.get_index_tickers(args.index)
        if tickers:
            ResultsDisplay.display_success(f"Found {len(tickers)} stocks in index '{args.index}'")

    elif args.file:
        ResultsDisplay.display_progress(f"Reading tickers from file: {args.file}")
        tickers = TickerListReader.read_csv(args.file)
        if tickers:
            ResultsDisplay.display_success(f"Read {len(tickers)} tickers from file")

    if not tickers:
        ResultsDisplay.display_error("No tickers found to analyze")
        sys.exit(1)

    # Analyze stocks
    analyze_stocks(
        tickers=tickers,
        profile=args.profile,
        top_n=args.top,
        verbose=args.verbose,
        max_workers=args.workers,
        output=args.output,
        output_format=args.output_format
    )


if __name__ == '__main__':
    main()
