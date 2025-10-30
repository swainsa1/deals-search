# Quick Start Guide

## Setup (5 minutes)

### 1. Set up your environment

```bash
# Create .env file with your OpenAI API key
cp .env.example .env
# Edit .env and add: OPENAI_API_KEY=your_key_here
```

### 2. Run the application

```bash
./run.sh
```

That's it! The API will start at `http://localhost:8000`

## Try It Out

### Open the interactive API docs

Visit: `http://localhost:8000/docs`

### Or use curl:

```bash
# Compare prices for Apple Watch
curl -X POST "http://localhost:8000/api/compare/name" \
  -H "Content-Type: application/json" \
  -d '{"product_name": "Apple Watch Series 9"}'
```

## Key Features

### 1. Configurable Retailers

Default retailers:
- Walmart
- Costco
- Best Buy
- Target
- Amazon

Add more via API:
```bash
curl -X POST "http://localhost:8000/api/retailers" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "NewEgg",
    "search_url_template": "https://www.newegg.com/p/pl?d={query}",
    "enabled": true
  }'
```

### 2. Personal Discounts

Add your store cards and memberships:

```bash
curl -X POST "http://localhost:8000/api/discounts" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Target RedCard",
    "description": "5% off all Target purchases",
    "discount_percentage": 5.0,
    "applicable_retailers": ["Target"]
  }'
```

The agent will automatically apply these when calculating the best deal!

### 3. Smart Analysis

The AI agent will:
1. Extract product details from URLs
2. Search all enabled retailers
3. Apply your personal discounts
4. Find the best deal
5. Provide detailed recommendations

## Example Output

```
Price Analysis for: Apple Watch Series 9

Found prices at 5 retailer(s):

1. Target: $379.00 (was $429.00, 11.7% off) [+5.0% personal discount applied]
   ⭐ BEST DEAL
2. Walmart: $399.00
3. Best Buy: $409.00
4. Amazon: $415.00
5. Costco: $419.00

Savings: $40.00 (9.5%) by choosing Target over Costco

Recommendations:
- Best deal includes your personal discount at Target
- Best Buy is only $30.00 more - consider convenience factors
```

## Configuration Files

See `config.example.json` for configuration structure.

## Programmatic Usage

See `example_usage.py` for Python examples without using the API.

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Explore the API at `http://localhost:8000/docs`
- Customize your retailers and discounts
- Integrate into your applications

## Troubleshooting

**Port 8000 already in use?**
```bash
# Run on a different port
uvicorn app.main:app --port 8080
```

**Module not found errors?**
```bash
# Activate virtual environment
source venv/bin/activate
pip install -r requirements.txt
```

**OpenAI API errors?**
- Check your API key in `.env`
- Verify you have credits in your OpenAI account
- Check network connectivity
