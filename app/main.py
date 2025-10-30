from fastapi import FastAPI, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, HttpUrl, Field
from typing import Optional, List
from app.agent import PriceComparisonAgent
from app.config.retailers import ShoppingConfig, DEFAULT_CONFIG, RetailerConfig, PersonalDiscount
from app.config.settings import settings
import logging

# Configure logging
logging.basicConfig(level=settings.log_level)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Price Comparison API",
    description="AI-powered price comparison agent using LangChain",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize agent
agent = PriceComparisonAgent(config=DEFAULT_CONFIG)


# Request/Response models
class CompareByURLRequest(BaseModel):
    """Request to compare prices by product URL"""
    product_url: str = Field(..., description="URL of the product to compare")

    class Config:
        json_schema_extra = {
            "example": {
                "product_url": "https://www.apple.com/shop/buy-watch/apple-watch"
            }
        }


class CompareByNameRequest(BaseModel):
    """Request to compare prices by product name"""
    product_name: str = Field(..., description="Name of the product to search for")

    class Config:
        json_schema_extra = {
            "example": {
                "product_name": "Apple Watch Series 9"
            }
        }


class UpdateConfigRequest(BaseModel):
    """Request to update shopping configuration"""
    retailers: Optional[List[RetailerConfig]] = None
    personal_discounts: Optional[List[PersonalDiscount]] = None


# API Endpoints
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Price Comparison API",
        "version": "1.0.0",
        "endpoints": {
            "compare_url": "/api/compare/url",
            "compare_name": "/api/compare/name",
            "config": "/api/config",
            "retailers": "/api/retailers",
            "discounts": "/api/discounts"
        }
    }


@app.post("/api/compare/url")
async def compare_by_url(request: CompareByURLRequest):
    """
    Compare prices for a product using its URL

    The agent will:
    1. Extract product details from the URL
    2. Search for the product at configured retailers
    3. Analyze prices and find the best deal
    """
    try:
        logger.info(f"Comparing prices for URL: {request.product_url}")
        result = agent.compare_prices(request.product_url)
        return {
            "success": True,
            "data": result
        }
    except Exception as e:
        logger.error(f"Error comparing prices: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/compare/name")
async def compare_by_name(request: CompareByNameRequest):
    """
    Compare prices for a product by name

    The agent will:
    1. Search for the product at configured retailers
    2. Analyze prices and find the best deal
    """
    try:
        logger.info(f"Comparing prices for product: {request.product_name}")
        result = agent.compare_prices_by_name(request.product_name)
        return {
            "success": True,
            "data": result
        }
    except Exception as e:
        logger.error(f"Error comparing prices: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/config")
async def get_config():
    """Get current shopping configuration"""
    return {
        "retailers": [r.model_dump() for r in agent.config.retailers],
        "personal_discounts": [d.model_dump() for d in agent.config.personal_discounts]
    }


@app.put("/api/config")
async def update_config(request: UpdateConfigRequest):
    """
    Update shopping configuration

    Allows you to:
    - Enable/disable retailers
    - Add/remove retailers
    - Update personal discounts
    """
    try:
        current_config = agent.config

        # Update retailers if provided
        if request.retailers is not None:
            current_config.retailers = request.retailers

        # Update personal discounts if provided
        if request.personal_discounts is not None:
            current_config.personal_discounts = request.personal_discounts

        # Update agent configuration
        agent.update_config(current_config)

        return {
            "success": True,
            "message": "Configuration updated successfully",
            "config": {
                "retailers": [r.model_dump() for r in current_config.retailers],
                "personal_discounts": [d.model_dump() for d in current_config.personal_discounts]
            }
        }
    except Exception as e:
        logger.error(f"Error updating config: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/retailers")
async def get_retailers():
    """Get list of all configured retailers"""
    return {
        "retailers": [r.model_dump() for r in agent.config.retailers],
        "enabled_count": len(agent.config.get_enabled_retailers())
    }


@app.get("/api/discounts")
async def get_discounts():
    """Get list of all personal discounts"""
    return {
        "discounts": [d.model_dump() for d in agent.config.personal_discounts]
    }


@app.post("/api/retailers")
async def add_retailer(retailer: RetailerConfig):
    """Add a new retailer to the configuration"""
    try:
        agent.config.retailers.append(retailer)
        agent.update_config(agent.config)
        return {
            "success": True,
            "message": f"Retailer '{retailer.name}' added successfully",
            "retailer": retailer.model_dump()
        }
    except Exception as e:
        logger.error(f"Error adding retailer: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/discounts")
async def add_discount(discount: PersonalDiscount):
    """Add a new personal discount to the configuration"""
    try:
        agent.config.personal_discounts.append(discount)
        agent.update_config(agent.config)
        return {
            "success": True,
            "message": f"Discount '{discount.name}' added successfully",
            "discount": discount.model_dump()
        }
    except Exception as e:
        logger.error(f"Error adding discount: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Price Comparison API"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
