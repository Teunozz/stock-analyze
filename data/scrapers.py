"""
Web scrapers for getting lists of stocks from indices and sectors.
"""

import pandas as pd
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)


class IndexScraper:
    """Scrapes stock lists from Wikipedia and other sources."""

    @staticmethod
    def get_sp500_constituents() -> Optional[pd.DataFrame]:
        """
        Get S&P 500 constituents from Wikipedia.

        Returns:
            DataFrame with columns: Symbol, Security, GICS Sector, GICS Sub-Industry
            or None if scraping fails
        """
        try:
            url = 'https://en.wikipedia.org/wiki/List_of_S%26P_500_companies'
            logger.info("Scraping S&P 500 constituents from Wikipedia...")

            # Read the first table (constituents) with a User-Agent header
            headers = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'}
            tables = pd.read_html(url, storage_options=headers)
            df = tables[0]

            # Standardize column names
            if 'Symbol' in df.columns:
                df = df.rename(columns={'Symbol': 'Ticker'})

            logger.info(f"Successfully fetched {len(df)} S&P 500 constituents")
            return df

        except Exception as e:
            logger.error(f"Error scraping S&P 500 constituents: {str(e)}")
            return None

    @staticmethod
    def get_nasdaq100_constituents() -> Optional[pd.DataFrame]:
        """
        Get Nasdaq-100 constituents from Wikipedia.

        Returns:
            DataFrame with columns: Ticker, Company, GICS Sector, GICS Sub-Industry
            or None if scraping fails
        """
        try:
            url = 'https://en.wikipedia.org/wiki/Nasdaq-100'
            logger.info("Scraping Nasdaq-100 constituents from Wikipedia...")

            # Read tables and find the constituents table with User-Agent header
            headers = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'}
            tables = pd.read_html(url, storage_options=headers)

            # The constituents table usually has 'Ticker' or 'Symbol' column
            df = None
            for table in tables:
                if 'Ticker' in table.columns or 'Symbol' in table.columns:
                    df = table
                    break

            if df is None:
                logger.error("Could not find constituents table in Nasdaq-100 Wikipedia page")
                return None

            # Standardize column names
            if 'Symbol' in df.columns:
                df = df.rename(columns={'Symbol': 'Ticker'})

            logger.info(f"Successfully fetched {len(df)} Nasdaq-100 constituents")
            return df

        except Exception as e:
            logger.error(f"Error scraping Nasdaq-100 constituents: {str(e)}")
            return None

    @staticmethod
    def get_index_tickers(index_name: str) -> Optional[List[str]]:
        """
        Get list of tickers for a specific index.

        Args:
            index_name: Name of the index (SP500, NASDAQ100, etc.)

        Returns:
            List of ticker symbols or None if index not supported
        """
        index_name = index_name.upper()

        if index_name in ['SP500', 'S&P500', 'SPX']:
            df = IndexScraper.get_sp500_constituents()
            if df is not None:
                return df['Ticker'].tolist()

        elif index_name in ['NASDAQ100', 'NDX', 'NASDAQ-100']:
            df = IndexScraper.get_nasdaq100_constituents()
            if df is not None:
                return df['Ticker'].tolist()

        else:
            logger.warning(f"Index {index_name} not supported")
            return None

    @staticmethod
    def get_sector_tickers(sector: str, index_name: str = 'SP500') -> Optional[List[str]]:
        """
        Get list of tickers for a specific sector within an index.

        Args:
            sector: Sector name (e.g., 'Technology', 'Healthcare')
            index_name: Index to filter from (default: SP500)

        Returns:
            List of ticker symbols or None if sector not found
        """
        index_name = index_name.upper()

        # Get the full index data
        if index_name in ['SP500', 'S&P500', 'SPX']:
            df = IndexScraper.get_sp500_constituents()
        elif index_name in ['NASDAQ100', 'NDX', 'NASDAQ-100']:
            df = IndexScraper.get_nasdaq100_constituents()
        else:
            logger.warning(f"Index {index_name} not supported")
            return None

        if df is None:
            return None

        # Find the sector column
        sector_col = None
        for col in df.columns:
            if 'sector' in col.lower():
                sector_col = col
                break

        if sector_col is None:
            logger.warning("Could not find sector column in data")
            return None

        # Filter by sector (case-insensitive partial match)
        sector_lower = sector.lower()
        mask = df[sector_col].str.lower().str.contains(sector_lower, na=False)
        filtered_df = df[mask]

        if len(filtered_df) == 0:
            logger.warning(f"No tickers found for sector: {sector}")
            logger.info(f"Available sectors: {df[sector_col].unique().tolist()}")
            return None

        logger.info(f"Found {len(filtered_df)} tickers in sector '{sector}'")
        return filtered_df['Ticker'].tolist()

    @staticmethod
    def list_sectors(index_name: str = 'SP500') -> Optional[List[str]]:
        """
        Get list of available sectors for an index.

        Args:
            index_name: Index name (default: SP500)

        Returns:
            List of sector names or None if index not supported
        """
        index_name = index_name.upper()

        # Get the full index data
        if index_name in ['SP500', 'S&P500', 'SPX']:
            df = IndexScraper.get_sp500_constituents()
        elif index_name in ['NASDAQ100', 'NDX', 'NASDAQ-100']:
            df = IndexScraper.get_nasdaq100_constituents()
        else:
            logger.warning(f"Index {index_name} not supported")
            return None

        if df is None:
            return None

        # Find the sector column
        sector_col = None
        for col in df.columns:
            if 'sector' in col.lower():
                sector_col = col
                break

        if sector_col is None:
            logger.warning("Could not find sector column in data")
            return None

        sectors = df[sector_col].unique().tolist()
        return sorted([s for s in sectors if pd.notna(s)])


class TickerListReader:
    """Reads ticker lists from CSV files."""

    @staticmethod
    def read_csv(file_path: str, ticker_column: str = 'ticker') -> Optional[List[str]]:
        """
        Read tickers from a CSV file.

        Args:
            file_path: Path to CSV file
            ticker_column: Name of the column containing tickers (default: 'ticker')

        Returns:
            List of ticker symbols or None if reading fails
        """
        try:
            df = pd.read_csv(file_path)

            # Try to find the ticker column (case-insensitive)
            ticker_col = None
            for col in df.columns:
                if col.lower() == ticker_column.lower():
                    ticker_col = col
                    break

            if ticker_col is None:
                # Try common alternative names
                for alt_name in ['symbol', 'stock', 'ticker_symbol']:
                    for col in df.columns:
                        if col.lower() == alt_name:
                            ticker_col = col
                            break
                    if ticker_col:
                        break

            if ticker_col is None:
                logger.error(f"Could not find ticker column in CSV. Available columns: {df.columns.tolist()}")
                return None

            tickers = df[ticker_col].dropna().tolist()
            logger.info(f"Read {len(tickers)} tickers from {file_path}")
            return tickers

        except Exception as e:
            logger.error(f"Error reading CSV file: {str(e)}")
            return None
