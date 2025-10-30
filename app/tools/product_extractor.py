import requests
from bs4 import BeautifulSoup
from typing import Optional
from langchain.tools import BaseTool
from pydantic import BaseModel, Field
from app.models.product import ProductDetails
import re


class ProductExtractorInput(BaseModel):
    """Input for product extractor tool"""
    url: str = Field(description="URL of the product to extract details from")


class ProductExtractorTool(BaseTool):
    """Tool to extract product details from a product URL"""

    name: str = "find_product_details"
    description: str = (
        "Extracts product details from a product URL. "
        "Input should be a valid product URL. "
        "Returns product name, brand, model, and other details."
    )
    args_schema: type[BaseModel] = ProductExtractorInput

    def _run(self, url: str) -> dict:
        """Extract product details from URL"""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')

            # Extract product details using common meta tags and patterns
            product_details = {
                'name': self._extract_name(soup),
                'brand': self._extract_brand(soup),
                'model': self._extract_model(soup),
                'description': self._extract_description(soup),
                'image_url': self._extract_image(soup),
                'original_url': url
            }

            # Determine category
            product_details['category'] = self._extract_category(soup, url)

            return product_details

        except Exception as e:
            return {
                'error': f"Failed to extract product details: {str(e)}",
                'original_url': url
            }

    def _extract_name(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract product name"""
        # Try meta tags first
        meta_title = soup.find('meta', property='og:title')
        if meta_title:
            return meta_title.get('content', '').strip()

        # Try title tag
        title = soup.find('title')
        if title:
            return title.text.strip()

        # Try h1
        h1 = soup.find('h1')
        if h1:
            return h1.text.strip()

        return "Unknown Product"

    def _extract_brand(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract product brand"""
        # Try meta tags
        meta_brand = soup.find('meta', property='og:brand')
        if meta_brand:
            return meta_brand.get('content', '').strip()

        # Try common brand patterns
        brand_patterns = [
            {'itemprop': 'brand'},
            {'class': re.compile(r'brand', re.I)},
        ]

        for pattern in brand_patterns:
            brand = soup.find(attrs=pattern)
            if brand:
                return brand.text.strip()

        return None

    def _extract_model(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract product model"""
        # Try meta tags
        meta_model = soup.find('meta', property='product:model')
        if meta_model:
            return meta_model.get('content', '').strip()

        # Try common model patterns
        model_patterns = [
            {'itemprop': 'model'},
            {'class': re.compile(r'model', re.I)},
        ]

        for pattern in model_patterns:
            model = soup.find(attrs=pattern)
            if model:
                return model.text.strip()

        return None

    def _extract_description(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract product description"""
        meta_desc = soup.find('meta', property='og:description')
        if meta_desc:
            return meta_desc.get('content', '').strip()

        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if meta_desc:
            return meta_desc.get('content', '').strip()

        return None

    def _extract_image(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract product image URL"""
        meta_image = soup.find('meta', property='og:image')
        if meta_image:
            return meta_image.get('content', '').strip()

        return None

    def _extract_category(self, soup: BeautifulSoup, url: str) -> Optional[str]:
        """Extract product category"""
        # Try breadcrumbs
        breadcrumbs = soup.find('nav', attrs={'aria-label': re.compile(r'breadcrumb', re.I)})
        if breadcrumbs:
            items = breadcrumbs.find_all('li')
            if len(items) > 1:
                return items[-2].text.strip()

        # Try meta category
        meta_category = soup.find('meta', property='product:category')
        if meta_category:
            return meta_category.get('content', '').strip()

        return None

    async def _arun(self, url: str) -> dict:
        """Async version - not implemented"""
        raise NotImplementedError("Async version not implemented")
