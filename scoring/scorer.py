"""
Stock scoring logic using weighted ratios and thresholds.
"""

from typing import Dict, List, Optional, Tuple
import logging
from config.scoring_profiles import ScoringProfiles
from scoring.thresholds import RatioThresholds

logger = logging.getLogger(__name__)


class StockScorer:
    """Calculates weighted scores for stocks based on financial ratios."""

    def __init__(self, profile: str = 'balanced'):
        """
        Initialize scorer with a specific investment profile.

        Args:
            profile: Investment profile name (value, growth, dividend, balanced)
        """
        self.profile = profile
        self.weights = ScoringProfiles.get_weights(profile)

    def score_stock(self, ratios: Dict[str, Optional[float]]) -> Dict:
        """
        Calculate the overall score for a stock.

        Args:
            ratios: Dictionary of ratio names to values

        Returns:
            Dictionary containing:
            - overall_score: Weighted average score (0-100)
            - ratio_scores: Individual scores for each ratio
            - available_ratios: Count of available ratios
            - total_ratios: Total number of ratios
        """
        ratio_scores = {}
        weighted_sum = 0
        weight_sum = 0

        for ratio_name, ratio_value in ratios.items():
            if ratio_value is None:
                ratio_scores[ratio_name] = None
                continue

            # Get normalized score (0-100)
            score = RatioThresholds.normalize_ratio(ratio_name, ratio_value)
            ratio_scores[ratio_name] = score

            # Apply weight from profile
            weight = self.weights.get(ratio_name, 5)  # Default weight of 5
            weighted_sum += score * weight
            weight_sum += weight

        # Calculate overall score
        if weight_sum > 0:
            overall_score = weighted_sum / weight_sum
        else:
            overall_score = 0

        available_ratios = sum(1 for v in ratios.values() if v is not None)
        total_ratios = len(ratios)

        return {
            'overall_score': round(overall_score, 2),
            'ratio_scores': ratio_scores,
            'available_ratios': available_ratios,
            'total_ratios': total_ratios,
            'coverage': round(available_ratios / total_ratios, 2) if total_ratios > 0 else 0
        }

    def score_multiple_stocks(self,
                             stocks_data: List[Dict]) -> List[Dict]:
        """
        Score multiple stocks and return them sorted by score.

        Args:
            stocks_data: List of stock data dictionaries, each containing:
                        - ticker: Stock ticker
                        - ratios: Dictionary of ratios

        Returns:
            List of scored stocks sorted by score (highest first), each containing:
            - ticker: Stock ticker
            - score: Overall score
            - ratios: Original ratios
            - ratio_scores: Individual ratio scores
            - coverage: Data coverage percentage
        """
        scored_stocks = []

        for stock_data in stocks_data:
            ticker = stock_data.get('ticker')
            ratios = stock_data.get('ratios', {})

            # Skip if insufficient data
            if not ratios:
                logger.warning(f"No ratios available for {ticker}, skipping")
                continue

            # Score the stock
            score_result = self.score_stock(ratios)

            scored_stocks.append({
                'ticker': ticker,
                'score': score_result['overall_score'],
                'ratios': ratios,
                'ratio_scores': score_result['ratio_scores'],
                'coverage': score_result['coverage'],
                'available_ratios': score_result['available_ratios'],
                'total_ratios': score_result['total_ratios']
            })

        # Sort by score (highest first)
        scored_stocks.sort(key=lambda x: x['score'], reverse=True)

        return scored_stocks

    def get_top_contributors(self,
                            ratio_scores: Dict[str, Optional[float]],
                            top_n: int = 5) -> List[Tuple[str, float, int]]:
        """
        Get the top contributing ratios to the score.

        Args:
            ratio_scores: Dictionary of ratio names to normalized scores
            top_n: Number of top contributors to return

        Returns:
            List of tuples (ratio_name, score, weight) sorted by contribution
        """
        contributions = []

        for ratio_name, score in ratio_scores.items():
            if score is None:
                continue

            weight = self.weights.get(ratio_name, 5)
            contribution = score * weight
            contributions.append((ratio_name, score, weight, contribution))

        # Sort by contribution (highest first)
        contributions.sort(key=lambda x: x[3], reverse=True)

        # Return top N with just name, score, weight
        return [(name, score, weight) for name, score, weight, _ in contributions[:top_n]]

    def get_bottom_contributors(self,
                               ratio_scores: Dict[str, Optional[float]],
                               bottom_n: int = 5) -> List[Tuple[str, float, int]]:
        """
        Get the bottom contributing ratios to the score (worst performers).

        Args:
            ratio_scores: Dictionary of ratio names to normalized scores
            bottom_n: Number of bottom contributors to return

        Returns:
            List of tuples (ratio_name, score, weight) sorted by contribution
        """
        contributions = []

        for ratio_name, score in ratio_scores.items():
            if score is None:
                continue

            weight = self.weights.get(ratio_name, 5)
            contribution = score * weight
            contributions.append((ratio_name, score, weight, contribution))

        # Sort by contribution (lowest first)
        contributions.sort(key=lambda x: x[3])

        # Return bottom N with just name, score, weight
        return [(name, score, weight) for name, score, weight, _ in contributions[:bottom_n]]

    def change_profile(self, profile: str):
        """
        Change the scoring profile.

        Args:
            profile: New profile name
        """
        self.profile = profile
        self.weights = ScoringProfiles.get_weights(profile)
        logger.info(f"Scoring profile changed to: {profile}")
