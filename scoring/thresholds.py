"""
Ratio thresholds and ideal ranges for scoring.
"""

from typing import Dict, Tuple


class RatioThresholds:
    """
    Defines ideal ranges for each financial ratio.

    For each ratio, we define:
    - ideal_low: Lower bound of ideal range (None if no lower bound)
    - ideal_high: Upper bound of ideal range (None if no upper bound)
    - better: 'lower' if lower values are better, 'higher' if higher values are better
    """

    THRESHOLDS = {
        # Valuation ratios - generally lower is better (cheaper)
        'pe_ratio': {
            'ideal_low': 5,
            'ideal_high': 20,
            'better': 'lower',
            'description': 'Price to Earnings Ratio'
        },
        'forward_pe': {
            'ideal_low': 5,
            'ideal_high': 18,
            'better': 'lower',
            'description': 'Forward P/E Ratio'
        },
        'peg_ratio': {
            'ideal_low': 0.5,
            'ideal_high': 1.5,
            'better': 'lower',
            'description': 'PEG Ratio (P/E to Growth)'
        },
        'price_to_book': {
            'ideal_low': 0.5,
            'ideal_high': 3,
            'better': 'lower',
            'description': 'Price to Book Ratio'
        },
        'price_to_sales': {
            'ideal_low': 0.5,
            'ideal_high': 2,
            'better': 'lower',
            'description': 'Price to Sales Ratio'
        },
        'ev_to_revenue': {
            'ideal_low': 1,
            'ideal_high': 5,
            'better': 'lower',
            'description': 'EV to Revenue'
        },
        'ev_to_ebitda': {
            'ideal_low': 5,
            'ideal_high': 15,
            'better': 'lower',
            'description': 'EV to EBITDA'
        },

        # Dividend ratios - higher yield is better, but payout should be sustainable
        'dividend_yield': {
            'ideal_low': 0.02,  # 2%
            'ideal_high': 0.06,  # 6%
            'better': 'higher',
            'description': 'Dividend Yield'
        },
        'payout_ratio': {
            'ideal_low': 0.3,  # 30%
            'ideal_high': 0.7,  # 70%
            'better': 'middle',  # Not too low (means not sharing profits) or too high (unsustainable)
            'description': 'Dividend Payout Ratio'
        },

        # Profitability ratios - higher is better
        'return_on_assets': {
            'ideal_low': 0.05,  # 5%
            'ideal_high': None,
            'better': 'higher',
            'description': 'Return on Assets'
        },
        'return_on_equity': {
            'ideal_low': 0.15,  # 15%
            'ideal_high': None,
            'better': 'higher',
            'description': 'Return on Equity'
        },
        'profit_margin': {
            'ideal_low': 0.10,  # 10%
            'ideal_high': None,
            'better': 'higher',
            'description': 'Profit Margin'
        },

        # Liquidity ratios - higher is better, but too high may indicate inefficiency
        'current_ratio': {
            'ideal_low': 1.5,
            'ideal_high': 3.0,
            'better': 'middle',
            'description': 'Current Ratio'
        },
        'quick_ratio': {
            'ideal_low': 1.0,
            'ideal_high': 2.5,
            'better': 'middle',
            'description': 'Quick Ratio'
        },

        # Leverage ratios - generally lower is better
        'debt_to_equity': {
            'ideal_low': None,
            'ideal_high': 100,  # 100% or 1.0
            'better': 'lower',
            'description': 'Debt to Equity Ratio'
        },
        'interest_coverage': {
            'ideal_low': 5,
            'ideal_high': None,
            'better': 'higher',
            'description': 'Interest Coverage Ratio'
        },

        # Efficiency ratios - higher is better
        'asset_turnover': {
            'ideal_low': 0.5,
            'ideal_high': None,
            'better': 'higher',
            'description': 'Asset Turnover'
        },
        'inventory_turnover': {
            'ideal_low': 4,
            'ideal_high': None,
            'better': 'higher',
            'description': 'Inventory Turnover'
        },
    }

    @classmethod
    def get_threshold(cls, ratio_name: str) -> Dict:
        """Get threshold information for a specific ratio."""
        return cls.THRESHOLDS.get(ratio_name, {})

    @classmethod
    def normalize_ratio(cls, ratio_name: str, value: float) -> float:
        """
        Normalize a ratio value to a 0-100 score based on ideal ranges.

        Args:
            ratio_name: Name of the ratio
            value: Actual ratio value

        Returns:
            Normalized score between 0 and 100
        """
        threshold = cls.get_threshold(ratio_name)
        if not threshold:
            return 50  # Default score if no threshold defined

        ideal_low = threshold.get('ideal_low')
        ideal_high = threshold.get('ideal_high')
        better = threshold.get('better')

        if better == 'lower':
            # Lower values are better
            if ideal_high is None:
                return 50  # Can't score without upper bound

            if ideal_low is not None and value <= ideal_low:
                return 100
            elif value >= ideal_high * 2:  # Beyond 2x the ideal high
                return 0
            else:
                # Linear interpolation
                base = ideal_low if ideal_low is not None else 0
                return max(0, 100 - ((value - base) / ideal_high) * 100)

        elif better == 'higher':
            # Higher values are better
            if ideal_low is None:
                return 50  # Can't score without lower bound

            if value >= ideal_high if ideal_high else value >= ideal_low * 3:
                return 100
            elif value <= ideal_low * 0.5:  # Below half the ideal low
                return 0
            else:
                # Linear interpolation
                target = ideal_high if ideal_high else ideal_low * 2
                return min(100, (value / target) * 100)

        elif better == 'middle':
            # Middle values are best (e.g., current ratio, payout ratio)
            if ideal_low is None or ideal_high is None:
                return 50

            middle = (ideal_low + ideal_high) / 2

            if ideal_low <= value <= ideal_high:
                # Within ideal range
                return 100
            elif value < ideal_low:
                # Below ideal range
                return max(0, (value / ideal_low) * 100)
            else:
                # Above ideal range
                return max(0, 100 - ((value - ideal_high) / ideal_high) * 50)

        return 50  # Default fallback
