"""
Terminal output display using rich library, with CSV/JSON export support.
"""

import csv
import json
import os
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from typing import List, Dict, Optional
from scoring.thresholds import RatioThresholds
from config.scoring_profiles import ScoringProfiles

console = Console()


class ResultsDisplay:
    """Displays stock analysis results in the terminal."""

    @staticmethod
    def display_scores(scored_stocks: List[Dict],
                      profile: str,
                      top_n: Optional[int] = None,
                      verbose: bool = False):
        """
        Display scored stocks in a table.

        Args:
            scored_stocks: List of scored stock dictionaries
            profile: Profile name used for scoring
            top_n: Number of top stocks to show (None = all)
            verbose: Show all ratios if True, otherwise show summary
        """
        if not scored_stocks:
            console.print("[red]No stocks to display[/red]")
            return

        # Limit to top N
        if top_n:
            scored_stocks = scored_stocks[:top_n]

        # Display header
        profile_desc = ScoringProfiles.get_profile(profile).get('description', '')
        console.print(Panel(
            f"[bold cyan]Stock Analysis Results[/bold cyan]\n"
            f"Profile: [yellow]{profile.upper()}[/yellow] - {profile_desc}\n"
            f"Showing: [green]{len(scored_stocks)}[/green] stocks",
            expand=False
        ))

        if verbose:
            ResultsDisplay._display_verbose_table(scored_stocks, profile)
        else:
            ResultsDisplay._display_summary_table(scored_stocks)

    @staticmethod
    def _display_summary_table(scored_stocks: List[Dict]):
        """Display summary table with key metrics."""
        table = Table(show_header=True, header_style="bold magenta")

        table.add_column("Rank", justify="center", style="cyan", width=6)
        table.add_column("Ticker", justify="left", style="bold", width=10)
        table.add_column("Score", justify="center", style="green", width=10)
        table.add_column("P/E", justify="right", width=8)
        table.add_column("P/B", justify="right", width=8)
        table.add_column("ROE", justify="right", width=8)
        table.add_column("Div Yield", justify="right", width=10)
        table.add_column("Debt/Eq", justify="right", width=10)
        table.add_column("Coverage", justify="center", width=10)

        for rank, stock in enumerate(scored_stocks, 1):
            ratios = stock['ratios']

            # Format values
            pe = ResultsDisplay._format_ratio(ratios.get('pe_ratio'))
            pb = ResultsDisplay._format_ratio(ratios.get('price_to_book'))
            roe = ResultsDisplay._format_percent(ratios.get('return_on_equity'))
            div_yield = ResultsDisplay._format_percent(ratios.get('dividend_yield'))
            debt_eq = ResultsDisplay._format_ratio(ratios.get('debt_to_equity'))
            coverage = f"{int(stock['coverage'] * 100)}%"

            # Color code score
            score = stock['score']
            if score >= 75:
                score_str = f"[bold green]{score:.1f}[/bold green]"
            elif score >= 50:
                score_str = f"[yellow]{score:.1f}[/yellow]"
            else:
                score_str = f"[red]{score:.1f}[/red]"

            table.add_row(
                str(rank),
                stock['ticker'],
                score_str,
                pe,
                pb,
                roe,
                div_yield,
                debt_eq,
                coverage
            )

        console.print(table)

    @staticmethod
    def _display_verbose_table(scored_stocks: List[Dict], profile: str):
        """Display detailed table with all ratios."""
        for rank, stock in enumerate(scored_stocks, 1):
            console.print(f"\n[bold cyan]#{rank} - {stock['ticker']}[/bold cyan]")
            console.print(f"Overall Score: [bold green]{stock['score']:.1f}[/bold green]/100")
            console.print(f"Data Coverage: {int(stock['coverage'] * 100)}%")

            # Create table for ratios
            table = Table(show_header=True, header_style="bold magenta")
            table.add_column("Ratio", justify="left", width=25)
            table.add_column("Value", justify="right", width=15)
            table.add_column("Score", justify="center", width=10)
            table.add_column("Weight", justify="center", width=10)

            ratios = stock['ratios']
            ratio_scores = stock['ratio_scores']
            weights = ScoringProfiles.get_weights(profile)

            # Sort by weight (highest first)
            sorted_ratios = sorted(
                ratios.items(),
                key=lambda x: weights.get(x[0], 0),
                reverse=True
            )

            for ratio_name, ratio_value in sorted_ratios:
                threshold = RatioThresholds.get_threshold(ratio_name)
                description = threshold.get('description', ratio_name)

                if ratio_value is None:
                    value_str = "[dim]N/A[/dim]"
                    score_str = "[dim]N/A[/dim]"
                else:
                    # Format value based on ratio type
                    if 'yield' in ratio_name or 'margin' in ratio_name or 'return' in ratio_name or 'payout' in ratio_name:
                        value_str = ResultsDisplay._format_percent(ratio_value)
                    else:
                        value_str = ResultsDisplay._format_ratio(ratio_value)

                    # Color code score
                    score = ratio_scores.get(ratio_name, 0)
                    if score >= 75:
                        score_str = f"[green]{score:.0f}[/green]"
                    elif score >= 50:
                        score_str = f"[yellow]{score:.0f}[/yellow]"
                    else:
                        score_str = f"[red]{score:.0f}[/red]"

                weight = weights.get(ratio_name, 0)
                weight_str = f"{weight}/10"

                table.add_row(description, value_str, score_str, weight_str)

            console.print(table)

    @staticmethod
    def _format_ratio(value: Optional[float]) -> str:
        """Format a ratio value for display."""
        if value is None:
            return "[dim]N/A[/dim]"
        return f"{value:.2f}"

    @staticmethod
    def _format_percent(value: Optional[float]) -> str:
        """Format a percentage value for display."""
        if value is None:
            return "[dim]N/A[/dim]"
        return f"{value * 100:.2f}%"

    @staticmethod
    def display_progress(message: str):
        """Display a progress message."""
        console.print(f"[blue]ℹ[/blue] {message}")

    @staticmethod
    def display_error(message: str):
        """Display an error message."""
        console.print(f"[red]✗[/red] {message}")

    @staticmethod
    def display_success(message: str):
        """Display a success message."""
        console.print(f"[green]✓[/green] {message}")

    @staticmethod
    def display_warning(message: str):
        """Display a warning message."""
        console.print(f"[yellow]⚠[/yellow] {message}")

    @staticmethod
    def list_profiles():
        """Display available scoring profiles."""
        console.print("\n[bold cyan]Available Scoring Profiles:[/bold cyan]\n")

        profiles = ScoringProfiles.list_profiles()
        for name, description in profiles.items():
            console.print(f"  [yellow]{name}[/yellow]: {description}")

        console.print()

    @staticmethod
    def list_sectors():
        """Display available sectors (from S&P 500)."""
        from data.scrapers import IndexScraper

        console.print("\n[blue]Fetching available sectors...[/blue]")
        sectors = IndexScraper.list_sectors('SP500')

        if sectors:
            console.print("\n[bold cyan]Available Sectors (S&P 500):[/bold cyan]\n")
            for sector in sectors:
                console.print(f"  • {sector}")
            console.print()
        else:
            console.print("[red]Could not fetch sectors[/red]")

    @staticmethod
    def export_results(scored_stocks: List[Dict],
                       profile: str,
                       output_path: str,
                       fmt: Optional[str] = None):
        """
        Export scored stocks to CSV or JSON.

        Args:
            scored_stocks: List of scored stock dictionaries
            profile: Profile name used for scoring
            output_path: File path to write to
            fmt: Format ('csv' or 'json'). If None, inferred from file extension.
        """
        if not scored_stocks:
            console.print("[red]No stocks to export[/red]")
            return

        if fmt is None:
            ext = os.path.splitext(output_path)[1].lower()
            fmt = 'json' if ext == '.json' else 'csv'

        if fmt == 'json':
            ResultsDisplay._export_json(scored_stocks, profile, output_path)
        else:
            ResultsDisplay._export_csv(scored_stocks, output_path)

        console.print(f"[green]✓[/green] Results exported to {output_path}")

    @staticmethod
    def _export_csv(scored_stocks: List[Dict], output_path: str):
        """Export results to CSV."""
        # Build a flat list of ratio names from the first stock
        ratio_names = sorted(scored_stocks[0]['ratios'].keys())

        fieldnames = ['rank', 'ticker', 'score', 'coverage'] + ratio_names

        with open(output_path, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()

            for rank, stock in enumerate(scored_stocks, 1):
                row = {
                    'rank': rank,
                    'ticker': stock['ticker'],
                    'score': stock['score'],
                    'coverage': stock['coverage'],
                }
                for name in ratio_names:
                    row[name] = stock['ratios'].get(name)
                writer.writerow(row)

    @staticmethod
    def _export_json(scored_stocks: List[Dict], profile: str, output_path: str):
        """Export results to JSON."""
        export_data = {
            'profile': profile,
            'stock_count': len(scored_stocks),
            'stocks': [],
        }

        for rank, stock in enumerate(scored_stocks, 1):
            export_data['stocks'].append({
                'rank': rank,
                'ticker': stock['ticker'],
                'score': stock['score'],
                'coverage': stock['coverage'],
                'ratios': stock['ratios'],
                'ratio_scores': stock['ratio_scores'],
            })

        with open(output_path, 'w') as f:
            json.dump(export_data, f, indent=2)
