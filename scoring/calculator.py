"""
Ratio calculator module for computing financial ratios from raw data.
"""

from typing import Dict, Optional
import logging

logger = logging.getLogger(__name__)


class RatioCalculator:
    """Calculates financial ratios from financial statement data."""

    @staticmethod
    def calculate_interest_coverage(ebit: Optional[float],
                                   interest_expense: Optional[float]) -> Optional[float]:
        """
        Calculate interest coverage ratio.

        Interest Coverage = EBIT / Interest Expense

        Higher is better (indicates ability to pay interest obligations)

        Args:
            ebit: Earnings Before Interest and Taxes
            interest_expense: Interest expense (should be positive)

        Returns:
            Interest coverage ratio or None if calculation not possible
        """
        if ebit is None or interest_expense is None:
            return None

        # Handle negative or zero interest expense
        if interest_expense <= 0:
            logger.debug("Interest expense is zero or negative, cannot calculate coverage")
            return None

        # Interest expense in financial statements is often negative, so we take absolute value
        return ebit / abs(interest_expense)

    @staticmethod
    def calculate_asset_turnover(revenue: Optional[float],
                                 total_assets: Optional[float]) -> Optional[float]:
        """
        Calculate asset turnover ratio.

        Asset Turnover = Revenue / Total Assets

        Higher is better (indicates efficient use of assets to generate revenue)

        Args:
            revenue: Total revenue
            total_assets: Total assets

        Returns:
            Asset turnover ratio or None if calculation not possible
        """
        if revenue is None or total_assets is None:
            return None

        if total_assets <= 0:
            logger.debug("Total assets is zero or negative, cannot calculate turnover")
            return None

        return revenue / total_assets

    @staticmethod
    def calculate_inventory_turnover(cogs: Optional[float],
                                     inventory: Optional[float]) -> Optional[float]:
        """
        Calculate inventory turnover ratio.

        Inventory Turnover = COGS / Inventory

        Higher is better (indicates efficient inventory management)
        Note: This ratio is most relevant for retail/manufacturing companies

        Args:
            cogs: Cost of Goods Sold (or Cost of Revenue)
            inventory: Inventory value

        Returns:
            Inventory turnover ratio or None if calculation not possible
        """
        if cogs is None or inventory is None:
            return None

        if inventory <= 0:
            logger.debug("Inventory is zero or negative, cannot calculate turnover")
            return None

        return cogs / inventory

    @classmethod
    def calculate_missing_ratios(cls, financial_data: Dict[str, Optional[float]]) -> Dict[str, Optional[float]]:
        """
        Calculate all three missing ratios from financial statement data.

        Args:
            financial_data: Dictionary with keys: ebit, interest_expense, revenue,
                          total_assets, cogs, inventory

        Returns:
            Dictionary with calculated ratios
        """
        return {
            'interest_coverage': cls.calculate_interest_coverage(
                financial_data.get('ebit'),
                financial_data.get('interest_expense')
            ),
            'asset_turnover': cls.calculate_asset_turnover(
                financial_data.get('revenue'),
                financial_data.get('total_assets')
            ),
            'inventory_turnover': cls.calculate_inventory_turnover(
                financial_data.get('cogs'),
                financial_data.get('inventory')
            )
        }

    @staticmethod
    def get_all_ratios(direct_ratios: Dict[str, Optional[float]],
                      calculated_ratios: Dict[str, Optional[float]]) -> Dict[str, Optional[float]]:
        """
        Combine direct ratios and calculated ratios into a single dictionary.

        Args:
            direct_ratios: Ratios extracted directly from yfinance
            calculated_ratios: Ratios calculated from financial statements

        Returns:
            Combined dictionary of all 16 ratios
        """
        all_ratios = direct_ratios.copy()
        all_ratios.update(calculated_ratios)
        return all_ratios

    @staticmethod
    def get_ratio_coverage(ratios: Dict[str, Optional[float]]) -> float:
        """
        Calculate what percentage of ratios are available (not None).

        Args:
            ratios: Dictionary of ratio names to values

        Returns:
            Percentage of available ratios (0.0 to 1.0)
        """
        if not ratios:
            return 0.0

        total = len(ratios)
        available = sum(1 for v in ratios.values() if v is not None)

        return available / total

    @staticmethod
    def is_sufficient_data(ratios: Dict[str, Optional[float]],
                          min_coverage: float = 0.7) -> bool:
        """
        Check if we have sufficient ratio coverage for scoring.

        Args:
            ratios: Dictionary of ratio names to values
            min_coverage: Minimum required coverage (default 70%)

        Returns:
            True if coverage is sufficient, False otherwise
        """
        coverage = RatioCalculator.get_ratio_coverage(ratios)
        return coverage >= min_coverage
