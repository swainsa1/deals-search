from pydantic import BaseModel, HttpUrl
from typing import Dict, List, Optional


class RetailerConfig(BaseModel):
    """Configuration for a single retailer"""
    name: str
    search_url_template: str  # Template with {query} placeholder
    enabled: bool = True

    class Config:
        json_schema_extra = {
            "example": {
                "name": "Walmart",
                "search_url_template": "https://www.walmart.com/search?q={query}",
                "enabled": True
            }
        }


class PersonalDiscount(BaseModel):
    """Configuration for personal discounts"""
    name: str
    description: str
    discount_percentage: float
    applicable_retailers: List[str]  # List of retailer names

    class Config:
        json_schema_extra = {
            "example": {
                "name": "Target RedCard",
                "description": "5% off all Target purchases",
                "discount_percentage": 5.0,
                "applicable_retailers": ["Target"]
            }
        }


class ShoppingConfig(BaseModel):
    """Main configuration for the shopping comparison system"""
    retailers: List[RetailerConfig]
    personal_discounts: List[PersonalDiscount] = []

    def get_enabled_retailers(self) -> List[RetailerConfig]:
        """Get list of enabled retailers"""
        return [r for r in self.retailers if r.enabled]

    def get_discount_for_retailer(self, retailer_name: str) -> Optional[PersonalDiscount]:
        """Get applicable discount for a specific retailer"""
        for discount in self.personal_discounts:
            if retailer_name in discount.applicable_retailers:
                return discount
        return None


# Default configuration
DEFAULT_CONFIG = ShoppingConfig(
    retailers=[
        RetailerConfig(
            name="Walmart",
            search_url_template="https://www.walmart.com/search?q={query}",
            enabled=True
        ),
        RetailerConfig(
            name="Costco",
            search_url_template="https://www.costco.com/CatalogSearch?keyword={query}",
            enabled=True
        ),
        RetailerConfig(
            name="Best Buy",
            search_url_template="https://www.bestbuy.com/site/searchpage.jsp?st={query}",
            enabled=True
        ),
        RetailerConfig(
            name="Target",
            search_url_template="https://www.target.com/s?searchTerm={query}",
            enabled=True
        ),
        RetailerConfig(
            name="Amazon",
            search_url_template="https://www.amazon.com/s?k={query}",
            enabled=True
        ),
    ],
    personal_discounts=[
        PersonalDiscount(
            name="Target RedCard",
            description="5% off all Target purchases",
            discount_percentage=5.0,
            applicable_retailers=["Target"]
        )
    ]
)
