# Price Comparison API

An AI-powered price comparison agent built with LangChain and FastAPI that helps you find the best deals across multiple retailers.

## Features

- **Product Price Comparison**: Compare prices across Walmart, Costco, Best Buy, Target, and Amazon
- **Personal Discounts**: Configure your personal discounts (e.g., Target RedCard 5% off)
- **Intelligent Analysis**: AI agent extracts product details and analyzes prices
- **Configurable Retailers**: Enable/disable retailers or add new ones
- **RESTful API**: Easy-to-use REST endpoints
- **Command Line Interface**: Interactive CLI for quick testing and usage

## Architecture

The system uses three main LangChain tools:

1. **find_product_details**: Extracts product information from a URL
2. **find_prices_in_retailer**: Searches for product prices at specific retailers
3. **run_price_analysis**: Analyzes and compares prices to find the best deal

## Installation

1. Clone the repository:
```bash
cd /Users/swainsa1/development/cl-code
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
# Edit .env and add your OpenAI API key
```

## Configuration

### Environment Variables

Create a `.env` file with:

```
OPENAI_API_KEY=your_openai_api_key_here
LOG_LEVEL=INFO
```

### Retailers Configuration

Retailers are configured in `app/config/retailers.py`. Default retailers include:

- Walmart
- Costco
- Best Buy
- Target
- Amazon

You can add/remove retailers via the API or by modifying the configuration file.

### Personal Discounts

Configure your personal discounts (like store credit cards) in the configuration:

```python
PersonalDiscount(
    name="Target RedCard",
    description="5% off all Target purchases",
    discount_percentage=5.0,
    applicable_retailers=["Target"]
)
```

## Usage

### Option 1: Command Line Interface (Quick Testing)

The easiest way to test the agent:

```bash
# Interactive mode
python cli.py interactive

# Or compare directly
python cli.py compare name "Apple Watch Series 9"
```

See [CLI_GUIDE.md](CLI_GUIDE.md) for complete CLI documentation.

### Option 2: API Server (Production Use)

### Starting the Server

```bash
python -m uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

### API Documentation

Once running, visit:
- Interactive API docs: `http://localhost:8000/docs`
- Alternative docs: `http://localhost:8000/redoc`

### Example API Calls

#### Compare Prices by URL

```bash
curl -X POST "http://localhost:8000/api/compare/url" \
  -H "Content-Type: application/json" \
  -d '{"product_url": "https://www.apple.com/shop/buy-watch/apple-watch"}'
```

#### Compare Prices by Product Name

```bash
curl -X POST "http://localhost:8000/api/compare/name" \
  -H "Content-Type: application/json" \
  -d '{"product_name": "Apple Watch Series 9"}'
```

#### Get Current Configuration

```bash
curl -X GET "http://localhost:8000/api/config"
```

#### Add a Personal Discount

```bash
curl -X POST "http://localhost:8000/api/discounts" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Costco Membership",
    "description": "Costco member pricing",
    "discount_percentage": 10.0,
    "applicable_retailers": ["Costco"]
  }'
```

#### Add a New Retailer

```bash
curl -X POST "http://localhost:8000/api/retailers" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "NewEgg",
    "search_url_template": "https://www.newegg.com/p/pl?d={query}",
    "enabled": true
  }'
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Root endpoint with API information |
| `/api/compare/url` | POST | Compare prices using product URL |
| `/api/compare/name` | POST | Compare prices using product name |
| `/api/config` | GET | Get current configuration |
| `/api/config` | PUT | Update configuration |
| `/api/retailers` | GET | List all retailers |
| `/api/retailers` | POST | Add a new retailer |
| `/api/discounts` | GET | List all personal discounts |
| `/api/discounts` | POST | Add a new personal discount |
| `/health` | GET | Health check endpoint |

## How It Works

1. **Product URL Input**: User provides a product URL (e.g., Apple Watch on Apple.com)

2. **Product Extraction**: The agent uses `find_product_details` to extract:
   - Product name
   - Brand
   - Model number
   - Description
   - Category

3. **Multi-Retailer Search**: The agent searches each enabled retailer using `find_prices_in_retailer`:
   - Searches for the product
   - Extracts price information
   - Checks for promotional discounts
   - Applies personal discounts if applicable

4. **Price Analysis**: The agent uses `run_price_analysis` to:
   - Compare all prices
   - Calculate savings
   - Identify the best deal
   - Generate recommendations

5. **Results**: Returns a comprehensive summary with:
   - Best price and retailer
   - All prices sorted by value
   - Savings analysis
   - Personalized recommendations

## Project Structure

```
cl-code/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application
│   ├── agent.py                # LangChain agent
│   ├── config/
│   │   ├── __init__.py
│   │   ├── settings.py         # Environment settings
│   │   └── retailers.py        # Retailer configuration
│   ├── models/
│   │   ├── __init__.py
│   │   └── product.py          # Data models
│   └── tools/
│       ├── __init__.py
│       ├── product_extractor.py    # Product detail extraction
│       ├── price_finder.py         # Price searching
│       └── price_analyzer.py       # Price analysis
├── tests/
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Considerations & Limitations

### Current Implementation

- **Web Scraping**: The current implementation uses basic web scraping. Real-world usage may require:
  - Selenium for JavaScript-heavy sites
  - Retailer-specific APIs where available
  - Rate limiting and retry logic
  - Proxy rotation to avoid blocking

- **Price Accuracy**: Prices are extracted using common HTML patterns. Accuracy depends on:
  - Website structure consistency
  - Proper HTML markup
  - Availability of meta tags

### Recommended Enhancements

1. **Caching**: Implement Redis caching for repeated queries
2. **Background Jobs**: Use Celery for async price fetching
3. **Database**: Store price history for trend analysis
4. **Authentication**: Add API key authentication
5. **Rate Limiting**: Implement rate limiting per user
6. **Retailer APIs**: Integrate official APIs where available
7. **Error Handling**: Enhanced retry logic and fallback strategies

## Future Features

- [ ] Price history tracking
- [ ] Price drop alerts
- [ ] Product availability notifications
- [ ] Browser extension
- [ ] Mobile app
- [ ] Price prediction using ML
- [ ] User accounts and saved products
- [ ] Affiliate link integration

## Contributing

Feel free to submit issues or pull requests to improve the API.

## License

MIT License

## Support

For questions or issues, please open an issue on GitHub.
