from pydantic import BaseModel, HttpUrl
from typing import Optional, List
from datetime import datetime


class ProductDetails(BaseModel):
    """Product details extracted from a URL"""
    name: str
    brand: Optional[str] = None
    model: Optional[str] = None
    category: Optional[str] = None
    description: Optional[str] = None
    image_url: Optional[str] = None
    original_url: str


class RetailerPrice(BaseModel):
    """Price information from a specific retailer"""
    retailer_name: str
    product_name: str
    price: float
    original_price: Optional[float] = None  # If on sale
    in_stock: bool = True
    product_url: Optional[str] = None
    discount_percentage: Optional[float] = None
    personal_discount_applied: Optional[float] = None  # Additional personal discount
    final_price: float  # Price after all discounts
    timestamp: datetime = datetime.now()


class PriceComparison(BaseModel):
    """Complete price comparison analysis"""
    product_details: ProductDetails
    prices: List[RetailerPrice]
    best_deal: Optional[RetailerPrice] = None
    summary: str
    timestamp: datetime = datetime.now()

    def calculate_best_deal(self) -> Optional[RetailerPrice]:
        """Calculate the best deal from available prices"""
        if not self.prices:
            return None
        return min(self.prices, key=lambda x: x.final_price)
