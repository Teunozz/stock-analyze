"""
Scoring profiles for different investment strategies.
"""

from typing import Dict


class ScoringProfiles:
    """
    Defines weights for each ratio across different investment profiles.

    Weights are on a scale of 0-10, where:
    - 0 = Not considered
    - 1-3 = Low importance
    - 4-7 = Medium importance
    - 8-10 = High importance
    """

    PROFILES = {
        'value': {
            'description': 'Focus on undervalued stocks with strong fundamentals',
            'weights': {
                # Valuation ratios - very important for value investing
                'pe_ratio': 10,
                'forward_pe': 9,
                'peg_ratio': 8,
                'price_to_book': 10,
                'price_to_sales': 9,
                'ev_to_revenue': 7,
                'ev_to_ebitda': 9,

                # Dividend ratios - moderately important
                'dividend_yield': 7,
                'payout_ratio': 5,

                # Profitability ratios - important to ensure quality
                'return_on_assets': 7,
                'return_on_equity': 8,
                'profit_margin': 7,

                # Liquidity ratios - moderately important
                'current_ratio': 6,
                'quick_ratio': 5,

                # Leverage ratios - important for financial health
                'debt_to_equity': 8,
                'interest_coverage': 7,

                # Efficiency ratios - less critical for value
                'asset_turnover': 4,
                'inventory_turnover': 3,
            }
        },

        'growth': {
            'description': 'Focus on high-growth companies with strong momentum',
            'weights': {
                # Valuation ratios - less important, growth stocks often trade at premium
                'pe_ratio': 4,
                'forward_pe': 6,
                'peg_ratio': 9,  # Very important - growth relative to valuation
                'price_to_book': 3,
                'price_to_sales': 5,
                'ev_to_revenue': 5,
                'ev_to_ebitda': 4,

                # Dividend ratios - not important for growth
                'dividend_yield': 1,
                'payout_ratio': 1,

                # Profitability ratios - very important
                'return_on_assets': 8,
                'return_on_equity': 10,  # Critical for growth
                'profit_margin': 9,

                # Liquidity ratios - moderately important
                'current_ratio': 5,
                'quick_ratio': 4,

                # Leverage ratios - moderate importance
                'debt_to_equity': 6,
                'interest_coverage': 5,

                # Efficiency ratios - important for growth
                'asset_turnover': 8,
                'inventory_turnover': 6,
            }
        },

        'dividend': {
            'description': 'Focus on stable dividend-paying companies',
            'weights': {
                # Valuation ratios - moderately important
                'pe_ratio': 6,
                'forward_pe': 6,
                'peg_ratio': 4,
                'price_to_book': 5,
                'price_to_sales': 5,
                'ev_to_revenue': 4,
                'ev_to_ebitda': 5,

                # Dividend ratios - most important!
                'dividend_yield': 10,
                'payout_ratio': 9,  # Must be sustainable

                # Profitability ratios - very important for sustainability
                'return_on_assets': 7,
                'return_on_equity': 8,
                'profit_margin': 8,

                # Liquidity ratios - important for dividend safety
                'current_ratio': 8,
                'quick_ratio': 7,

                # Leverage ratios - very important for dividend safety
                'debt_to_equity': 9,
                'interest_coverage': 10,  # Critical - must be able to pay debt and dividends

                # Efficiency ratios - less important
                'asset_turnover': 4,
                'inventory_turnover': 3,
            }
        },

        'balanced': {
            'description': 'Balanced approach across all factors',
            'weights': {
                'pe_ratio': 7,
                'forward_pe': 7,
                'peg_ratio': 7,
                'price_to_book': 7,
                'price_to_sales': 6,
                'ev_to_revenue': 6,
                'ev_to_ebitda': 7,
                'dividend_yield': 6,
                'payout_ratio': 5,
                'return_on_assets': 7,
                'return_on_equity': 8,
                'profit_margin': 7,
                'current_ratio': 6,
                'quick_ratio': 5,
                'debt_to_equity': 7,
                'interest_coverage': 7,
                'asset_turnover': 6,
                'inventory_turnover': 5,
            }
        }
    }

    @classmethod
    def get_profile(cls, profile_name: str) -> Dict:
        """
        Get a scoring profile by name.

        Args:
            profile_name: Name of the profile (value, growth, dividend, balanced)

        Returns:
            Dictionary containing profile description and weights
        """
        return cls.PROFILES.get(profile_name, cls.PROFILES['balanced'])

    @classmethod
    def list_profiles(cls) -> Dict[str, str]:
        """
        Get a dictionary of profile names to descriptions.

        Returns:
            Dictionary mapping profile names to descriptions
        """
        return {
            name: profile['description']
            for name, profile in cls.PROFILES.items()
        }

    @classmethod
    def get_weights(cls, profile_name: str) -> Dict[str, int]:
        """
        Get just the weights for a specific profile.

        Args:
            profile_name: Name of the profile

        Returns:
            Dictionary of ratio names to weights
        """
        profile = cls.get_profile(profile_name)
        return profile.get('weights', {})
