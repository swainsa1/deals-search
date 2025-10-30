# Testing Guide

This guide will help you test the Price Comparison Agent.

## Prerequisites

Before testing, make sure you have:

1. **Python 3.8+** installed
2. **OpenAI API Key** (get one at https://platform.openai.com/api-keys)
3. **Internet connection** for web scraping

## Setup for Testing

### 1. Install Dependencies

```bash
# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install requirements
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
# Create .env file
cp .env.example .env

# Edit .env and add your API key
echo "OPENAI_API_KEY=your_actual_api_key_here" > .env
```

## Testing the CLI

### Test 1: Basic CLI Help

```bash
python cli.py --help
```

**Expected output:**
```
usage: cli.py [-h] {compare,config,interactive} ...

Price Comparison Agent - Find the best deals across retailers
...
```

### Test 2: Show Configuration

```bash
python cli.py config show
```

**Expected output:**
- List of 5 default retailers (Walmart, Costco, Best Buy, Target, Amazon)
- Default personal discounts (Target RedCard)

### Test 3: Interactive Mode

```bash
python cli.py interactive
```

**Try these commands in interactive mode:**

1. Show help: `help`
2. View config: `config`
3. Compare a product: `compare name MacBook Air M2`
4. Exit: `quit`

### Test 4: Compare by Product Name

```bash
python cli.py compare name "Apple AirPods Pro"
```

**What to expect:**
- Agent searches across enabled retailers
- Finds prices at multiple stores
- Applies personal discounts
- Shows best deal with savings analysis

**Note:** This test makes real API calls to OpenAI and attempts web scraping. It may take 30-60 seconds.

### Test 5: Compare by URL

```bash
python cli.py compare url "https://www.apple.com/airpods-pro/"
```

**What to expect:**
- Extracts product details from URL
- Searches retailers for that product
- Returns price comparison

### Test 6: Add Custom Retailer

```bash
python cli.py config add-retailer
```

**Interactive prompts:**
```
Retailer name: TestRetailer
URL template: https://test.com/search?q={query}
Enable this retailer? (y/n): y
```

**Expected:** Successfully adds the retailer (note: it won't persist after restart)

### Test 7: Add Custom Discount

```bash
python cli.py config add-discount
```

**Interactive prompts:**
```
Discount name: Test Discount
Description: Test discount for testing
Discount percentage: 10
Applicable retailers: Walmart, Target
```

**Expected:** Successfully adds the discount

## Testing the API

### Test 1: Start the API Server

```bash
python -m uvicorn app.main:app --reload
```

**Expected output:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

### Test 2: Access API Documentation

Visit in browser: http://localhost:8000/docs

**Expected:** Interactive Swagger UI with all endpoints

### Test 3: Health Check

```bash
curl http://localhost:8000/health
```

**Expected output:**
```json
{
  "status": "healthy",
  "service": "Price Comparison API"
}
```

### Test 4: Get Configuration

```bash
curl http://localhost:8000/api/config
```

**Expected:** JSON with retailers and personal_discounts

### Test 5: Compare by Name (API)

```bash
curl -X POST "http://localhost:8000/api/compare/name" \
  -H "Content-Type: application/json" \
  -d '{"product_name": "Apple AirPods Pro"}'
```

**Expected:** JSON response with comparison results

### Test 6: Compare by URL (API)

```bash
curl -X POST "http://localhost:8000/api/compare/url" \
  -H "Content-Type: application/json" \
  -d '{"product_url": "https://www.apple.com/airpods-pro/"}'
```

**Expected:** JSON response with comparison results

## Testing Individual Components

### Test Product Extractor Tool

```python
from app.tools.product_extractor import ProductExtractorTool

tool = ProductExtractorTool()
result = tool._run("https://www.apple.com/airpods-pro/")
print(result)
```

**Expected:** Dictionary with product details (name, brand, etc.)

### Test Price Finder Tool

```python
from app.tools.price_finder import PriceFinderTool
from app.config.retailers import DEFAULT_CONFIG

tool = PriceFinderTool(config=DEFAULT_CONFIG)
result = tool._run("Apple AirPods Pro", "Walmart")
print(result)
```

**Expected:** Dictionary with price information

### Test Price Analyzer Tool

```python
import json
from app.tools.price_analyzer import PriceAnalyzerTool

tool = PriceAnalyzerTool()
prices = [
    {"retailer_name": "Walmart", "price": 199.99, "final_price": 199.99, "product_name": "AirPods Pro"},
    {"retailer_name": "Target", "price": 189.99, "final_price": 180.49, "product_name": "AirPods Pro", "personal_discount_applied": 5.0}
]
result = tool._run(json.dumps(prices), "Apple AirPods Pro")
print(result['summary'])
```

**Expected:** Analysis showing Target as best deal with 5% discount

## Troubleshooting Tests

### Issue: "No module named 'langchain'"

**Solution:**
```bash
pip install -r requirements.txt
```

### Issue: "OPENAI_API_KEY not found"

**Solution:**
1. Create `.env` file
2. Add `OPENAI_API_KEY=your_key`

### Issue: "Could not find price information"

**Possible causes:**
- Retailer website structure changed
- Website blocking scraping
- Network issues

**Solution:** This is expected for some retailers. The scraping logic is simplified for demonstration.

### Issue: API Rate Limits

If you're testing frequently, you might hit OpenAI rate limits.

**Solution:** Wait a few minutes between tests or upgrade your OpenAI plan.

### Issue: Slow Performance

**Expected behavior:** Searching 5 retailers can take 30-60 seconds.

**To speed up:**
1. Reduce number of enabled retailers
2. Test with fewer retailers in config

## Test Results Checklist

After running all tests, verify:

- [ ] CLI help displays correctly
- [ ] Configuration shows all retailers
- [ ] Interactive mode works
- [ ] Can compare by product name
- [ ] Can compare by URL
- [ ] Can add custom retailer
- [ ] Can add custom discount
- [ ] API server starts successfully
- [ ] API docs are accessible
- [ ] Health check endpoint works
- [ ] API comparison endpoints work
- [ ] Individual tools work in isolation

## Known Limitations

1. **Web Scraping Accuracy**: Simplified HTML parsing may not work for all retailers
2. **Rate Limiting**: No rate limiting implemented
3. **Caching**: No caching, every request fetches fresh data
4. **Persistence**: Configuration changes don't persist after restart
5. **Error Handling**: Basic error handling, production would need more robust handling

## Next Steps

After successful testing:

1. Review the code in `app/` directory
2. Customize retailers in `app/config/retailers.py`
3. Add more sophisticated scraping logic
4. Implement caching for better performance
5. Add database for price history
6. Deploy to production (see deployment guide)

## Getting Help

If tests fail or you encounter issues:

1. Check this guide's troubleshooting section
2. Review the error messages carefully
3. Ensure all prerequisites are met
4. Check that `.env` is configured correctly
5. Verify internet connectivity
