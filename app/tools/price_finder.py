import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
from langchain.tools import BaseTool
from pydantic import BaseModel, Field
from app.config.retailers import ShoppingConfig, DEFAULT_CONFIG
from app.models.product import RetailerPrice
from datetime import datetime
import re
import urllib.parse


class PriceFinderInput(BaseModel):
    """Input for price finder tool"""
    product_name: str = Field(description="Name of the product to search for")
    retailer_name: str = Field(description="Name of the retailer to search in")


class PriceFinderTool(BaseTool):
    """Tool to find product prices at specific retailers"""

    name: str = "find_prices_in_retailer"
    description: str = (
        "Searches for a product at a specific retailer and returns price information. "
        "Input should be the product name and retailer name. "
        "Returns price, availability, and product URL."
    )
    args_schema: type[BaseModel] = PriceFinderInput
    config: ShoppingConfig = Field(default=DEFAULT_CONFIG)

    def _run(self, product_name: str, retailer_name: str) -> dict:
        """Find prices for a product at a specific retailer"""
        try:
            # Find the retailer configuration
            retailer = next(
                (r for r in self.config.retailers if r.name.lower() == retailer_name.lower()),
                None
            )

            if not retailer:
                return {
                    'error': f"Retailer '{retailer_name}' not found in configuration"
                }

            # Build search URL
            search_query = urllib.parse.quote(product_name)
            search_url = retailer.search_url_template.format(query=search_query)

            # Fetch search results
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(search_url, headers=headers, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')

            # Extract price information (retailer-specific logic)
            price_info = self._extract_price_info(soup, retailer_name)

            if not price_info:
                return {
                    'retailer_name': retailer_name,
                    'product_name': product_name,
                    'error': 'Could not find price information',
                    'search_url': search_url
                }

            # Check for personal discounts
            personal_discount = self.config.get_discount_for_retailer(retailer_name)
            personal_discount_amount = 0.0

            if personal_discount:
                personal_discount_amount = personal_discount.discount_percentage
                price_info['personal_discount_applied'] = personal_discount_amount
                # Apply personal discount to final price
                discount_multiplier = 1 - (personal_discount_amount / 100)
                price_info['final_price'] = price_info.get('price', 0) * discount_multiplier
            else:
                price_info['final_price'] = price_info.get('price', 0)

            price_info['retailer_name'] = retailer_name
            price_info['search_url'] = search_url
            price_info['timestamp'] = datetime.now().isoformat()

            return price_info

        except Exception as e:
            return {
                'retailer_name': retailer_name,
                'product_name': product_name,
                'error': f"Failed to find prices: {str(e)}"
            }

    def _extract_price_info(self, soup: BeautifulSoup, retailer_name: str) -> Optional[Dict]:
        """Extract price information from search results"""
        # This is a simplified version - in production, you'd have
        # retailer-specific selectors and parsing logic

        price_info = {}

        # Try to find price using common patterns
        price_patterns = [
            {'class': re.compile(r'price', re.I)},
            {'itemprop': 'price'},
            {'data-price': True},
        ]

        price_element = None
        for pattern in price_patterns:
            price_element = soup.find(attrs=pattern)
            if price_element:
                break

        if not price_element:
            return None

        # Extract price value
        price_text = price_element.get('content') or price_element.text
        price_value = self._parse_price(price_text)

        if price_value is None:
            return None

        price_info['price'] = price_value

        # Try to find original price (if on sale)
        original_price_patterns = [
            {'class': re.compile(r'original.*price|was.*price', re.I)},
            {'class': re.compile(r'strike|line-through', re.I)},
        ]

        for pattern in original_price_patterns:
            original_element = soup.find(attrs=pattern)
            if original_element:
                original_price = self._parse_price(original_element.text)
                if original_price and original_price > price_value:
                    price_info['original_price'] = original_price
                    price_info['discount_percentage'] = round(
                        ((original_price - price_value) / original_price) * 100, 2
                    )
                break

        # Try to find product name
        product_name_patterns = [
            {'class': re.compile(r'product.*title|product.*name', re.I)},
            {'itemprop': 'name'},
        ]

        for pattern in product_name_patterns:
            name_element = soup.find(attrs=pattern)
            if name_element:
                price_info['product_name'] = name_element.text.strip()
                break

        # Try to find product URL
        link = soup.find('a', href=re.compile(r'/product/|/p/|/item/', re.I))
        if link:
            href = link.get('href', '')
            if href.startswith('/'):
                # Construct full URL based on retailer
                base_urls = {
                    'walmart': 'https://www.walmart.com',
                    'costco': 'https://www.costco.com',
                    'best buy': 'https://www.bestbuy.com',
                    'target': 'https://www.target.com',
                    'amazon': 'https://www.amazon.com',
                }
                base_url = base_urls.get(retailer_name.lower(), '')
                price_info['product_url'] = base_url + href
            else:
                price_info['product_url'] = href

        price_info['in_stock'] = True  # Assume in stock if we found it

        return price_info

    def _parse_price(self, price_text: str) -> Optional[float]:
        """Parse price from text"""
        if not price_text:
            return None

        # Remove currency symbols and whitespace
        price_text = re.sub(r'[^\d.,]', '', price_text)

        # Handle comma as decimal separator
        if ',' in price_text and '.' in price_text:
            # Format like 1,234.56
            price_text = price_text.replace(',', '')
        elif ',' in price_text:
            # Format like 1,99 (European)
            price_text = price_text.replace(',', '.')

        try:
            return float(price_text)
        except ValueError:
            return None

    async def _arun(self, product_name: str, retailer_name: str) -> dict:
        """Async version - not implemented"""
        raise NotImplementedError("Async version not implemented")
