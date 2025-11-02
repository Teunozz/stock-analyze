"""
Data fetcher module for retrieving stock data using yfinance.
"""

import yfinance as yf
from typing import Dict, Optional, Any
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class StockDataFetcher:
    """Fetches stock data from Yahoo Finance using yfinance."""

    def __init__(self):
        self.cache = {}

    def fetch_stock_data(self, ticker: str) -> Optional[Dict[str, Any]]:
        """
        Fetch all relevant data for a given ticker.

        Args:
            ticker: Stock ticker symbol (e.g., 'AAPL')

        Returns:
            Dictionary containing stock info and financial statements, or None if fetch fails
        """
        if ticker in self.cache:
            logger.info(f"Using cached data for {ticker}")
            return self.cache[ticker]

        try:
            logger.info(f"Fetching data for {ticker}...")
            stock = yf.Ticker(ticker)

            # Get basic info
            info = stock.info

            # Check if we got valid data
            if not info or 'symbol' not in info:
                logger.warning(f"No data found for {ticker}")
                return None

            # Get financial statements for ratio calculations
            balance_sheet = stock.balance_sheet
            income_stmt = stock.income_stmt

            data = {
                'ticker': ticker,
                'info': info,
                'balance_sheet': balance_sheet,
                'income_stmt': income_stmt,
                'ratios': self._extract_ratios(info)
            }

            self.cache[ticker] = data
            return data

        except Exception as e:
            logger.error(f"Error fetching data for {ticker}: {str(e)}")
            return None

    def _extract_ratios(self, info: Dict[str, Any]) -> Dict[str, Optional[float]]:
        """
        Extract the 13 directly available ratios from ticker.info.

        Args:
            info: Dictionary from ticker.info

        Returns:
            Dictionary of ratio names to values (None if not available)
        """
        # Map our ratio names to yfinance field names
        ratio_mapping = {
            # Valuation ratios
            'pe_ratio': 'trailingPE',
            'forward_pe': 'forwardPE',
            'peg_ratio': 'pegRatio',
            'price_to_book': 'priceToBook',
            'price_to_sales': 'priceToSalesTrailing12Months',

            # Enterprise value ratios
            'ev_to_revenue': 'enterpriseToRevenue',
            'ev_to_ebitda': 'enterpriseToEbitda',

            # Dividend ratios
            'dividend_yield': 'dividendYield',
            'payout_ratio': 'payoutRatio',

            # Profitability ratios
            'return_on_assets': 'returnOnAssets',
            'return_on_equity': 'returnOnEquity',
            'profit_margin': 'profitMargins',

            # Liquidity ratios
            'current_ratio': 'currentRatio',
            'quick_ratio': 'quickRatio',

            # Leverage ratios
            'debt_to_equity': 'debtToEquity',
        }

        ratios = {}
        for our_name, yf_name in ratio_mapping.items():
            value = info.get(yf_name)
            # Convert to float if it's a valid number, otherwise None
            if value is not None and value != 'N/A':
                try:
                    ratios[our_name] = float(value)
                except (ValueError, TypeError):
                    ratios[our_name] = None
            else:
                ratios[our_name] = None

        return ratios

    def get_financial_statement_data(self, data: Dict[str, Any]) -> Dict[str, Optional[float]]:
        """
        Extract data from financial statements needed to calculate the 3 missing ratios.

        Args:
            data: Stock data dictionary from fetch_stock_data()

        Returns:
            Dictionary with financial statement items
        """
        try:
            balance_sheet = data['balance_sheet']
            income_stmt = data['income_stmt']

            result = {}

            # Get most recent column (usually index 0)
            if not balance_sheet.empty:
                bs_latest = balance_sheet.iloc[:, 0]

                # For asset turnover
                result['total_assets'] = bs_latest.get('Total Assets', None)

                # For inventory turnover
                result['inventory'] = bs_latest.get('Inventory', None)

                # For interest coverage (get interest expense from income statement)

            if not income_stmt.empty:
                is_latest = income_stmt.iloc[:, 0]

                # For asset turnover
                result['revenue'] = is_latest.get('Total Revenue', None)

                # For inventory turnover
                result['cogs'] = is_latest.get('Cost Of Revenue', None)

                # For interest coverage
                result['ebit'] = is_latest.get('EBIT', None)
                result['interest_expense'] = is_latest.get('Interest Expense', None)

                # If EBIT not available, calculate from operating income
                if result['ebit'] is None:
                    operating_income = is_latest.get('Operating Income', None)
                    if operating_income is not None:
                        result['ebit'] = operating_income

            return result

        except Exception as e:
            logger.error(f"Error extracting financial statement data: {str(e)}")
            return {}

    def clear_cache(self):
        """Clear the cached stock data."""
        self.cache.clear()
        logger.info("Cache cleared")
