from typing import List, Dict, Any
from langchain.tools import BaseTool
from pydantic import BaseModel, Field
from app.models.product import RetailerPrice, PriceComparison
from datetime import datetime
import json


class PriceAnalyzerInput(BaseModel):
    """Input for price analyzer tool"""
    prices: str = Field(description="JSON string of price data from different retailers")
    product_name: str = Field(description="Name of the product being analyzed")


class PriceAnalyzerTool(BaseTool):
    """Tool to analyze and compare prices across retailers"""

    name: str = "run_price_analysis"
    description: str = (
        "Analyzes price data from multiple retailers and generates a comparison summary. "
        "Input should be a JSON string containing price information from different retailers "
        "and the product name. Returns the best deal, savings analysis, and recommendations."
    )
    args_schema: type[BaseModel] = PriceAnalyzerInput

    def _run(self, prices: str, product_name: str) -> dict:
        """Analyze prices and generate comparison summary"""
        try:
            # Parse price data
            price_data = json.loads(prices) if isinstance(prices, str) else prices

            if not isinstance(price_data, list):
                price_data = [price_data]

            # Filter out entries with errors
            valid_prices = [p for p in price_data if 'error' not in p and 'price' in p]

            if not valid_prices:
                return {
                    'error': 'No valid price data found',
                    'product_name': product_name
                }

            # Sort prices by final_price
            sorted_prices = sorted(valid_prices, key=lambda x: x.get('final_price', x.get('price', float('inf'))))

            best_deal = sorted_prices[0]
            worst_deal = sorted_prices[-1]

            # Calculate savings
            max_savings = worst_deal.get('final_price', worst_deal.get('price', 0)) - \
                         best_deal.get('final_price', best_deal.get('price', 0))

            savings_percentage = 0
            if worst_deal.get('final_price', worst_deal.get('price', 0)) > 0:
                savings_percentage = (max_savings / worst_deal.get('final_price', worst_deal.get('price', 1))) * 100

            # Generate summary
            summary_parts = []
            summary_parts.append(f"Price Analysis for: {product_name}")
            summary_parts.append(f"\nFound prices at {len(valid_prices)} retailer(s):")

            for i, price in enumerate(sorted_prices, 1):
                retailer = price.get('retailer_name', 'Unknown')
                base_price = price.get('price', 0)
                final_price = price.get('final_price', base_price)
                product_url = price.get('product_url', 'N/A')

                price_line = f"\n{i}. {retailer}: ${final_price:.2f}"

                # Add discount info
                if price.get('original_price'):
                    price_line += f" (was ${price['original_price']:.2f}, {price.get('discount_percentage', 0):.1f}% off)"

                # Add personal discount info
                if price.get('personal_discount_applied'):
                    price_line += f" [+{price['personal_discount_applied']:.1f}% personal discount applied]"

                summary_parts.append(price_line)

                if i == 1:
                    summary_parts.append(f"   ⭐ BEST DEAL")

            # Add savings summary
            summary_parts.append(f"\n\nSavings: ${max_savings:.2f} ({savings_percentage:.1f}%) by choosing {best_deal.get('retailer_name')} over {worst_deal.get('retailer_name')}")

            # Add recommendations
            summary_parts.append("\n\nRecommendations:")

            if best_deal.get('personal_discount_applied'):
                summary_parts.append(f"- Best deal includes your personal discount at {best_deal.get('retailer_name')}")

            # Check for close alternatives
            if len(sorted_prices) > 1:
                second_best = sorted_prices[1]
                price_diff = second_best.get('final_price', 0) - best_deal.get('final_price', 0)
                if price_diff < 5:  # Less than $5 difference
                    summary_parts.append(f"- {second_best.get('retailer_name')} is only ${price_diff:.2f} more - consider convenience factors")

            # Check for promotional discounts
            promo_deals = [p for p in sorted_prices if p.get('discount_percentage', 0) > 20]
            if promo_deals:
                summary_parts.append(f"- {len(promo_deals)} retailer(s) have promotional discounts over 20%")

            summary = "\n".join(summary_parts)

            return {
                'product_name': product_name,
                'prices_found': len(valid_prices),
                'best_deal': best_deal,
                'all_prices': sorted_prices,
                'max_savings': round(max_savings, 2),
                'savings_percentage': round(savings_percentage, 2),
                'summary': summary,
                'timestamp': datetime.now().isoformat()
            }

        except json.JSONDecodeError as e:
            return {
                'error': f"Invalid JSON format: {str(e)}",
                'product_name': product_name
            }
        except Exception as e:
            return {
                'error': f"Analysis failed: {str(e)}",
                'product_name': product_name
            }

    async def _arun(self, prices: str, product_name: str) -> dict:
        """Async version - not implemented"""
        raise NotImplementedError("Async version not implemented")
