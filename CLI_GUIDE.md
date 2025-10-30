# Command Line Interface Guide

The Price Comparison Agent includes a powerful CLI for testing and using the agent directly from your terminal.

## Quick Start

```bash
# Make sure you have set up your .env file with OPENAI_API_KEY
python cli.py interactive
```

## Usage Modes

### 1. Interactive Mode (Recommended for testing)

Start an interactive session:

```bash
python cli.py interactive
```

Available commands in interactive mode:
- `compare url <url>` - Compare prices from a product URL
- `compare name <product>` - Compare prices by product name
- `config` - Show current configuration
- `add retailer` - Add a new retailer interactively
- `add discount` - Add a personal discount interactively
- `help` - Show help message
- `quit` - Exit

**Example session:**
```
>>> compare name Apple Watch Series 9
🔍 Searching for: Apple Watch Series 9
📍 Checking retailers: Walmart, Costco, Best Buy, Target, Amazon
⏳ Please wait while I search...

[Results appear here...]

>>> config
[Shows retailers and discounts]

>>> quit
Goodbye! 👋
```

### 2. Command Mode

Run single commands directly:

#### Compare by Product Name
```bash
python cli.py compare name "Apple Watch Series 9"
```

#### Compare by URL
```bash
python cli.py compare url "https://www.apple.com/shop/buy-watch/apple-watch"
```

#### Show Configuration
```bash
python cli.py config show
```

#### Add Retailer
```bash
python cli.py config add-retailer
```
Follow the interactive prompts to add a new retailer.

#### Add Personal Discount
```bash
python cli.py config add-discount
```
Follow the interactive prompts to add a discount.

## Examples

### Example 1: Compare Apple Watch Prices

```bash
python cli.py compare name "Apple Watch Series 9"
```

Output:
```
======================================================================
🛍️  PRICE COMPARISON AGENT
======================================================================

🔍 Searching for: Apple Watch Series 9

📍 Checking retailers: Walmart, Costco, Best Buy, Target, Amazon

⏳ Please wait while I search...

──────────────────────────────────────────────────────────────────────
  RESULTS
──────────────────────────────────────────────────────────────────────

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

### Example 2: View Configuration

```bash
python cli.py config show
```

Output:
```
======================================================================
🛍️  PRICE COMPARISON AGENT
======================================================================

──────────────────────────────────────────────────────────────────────
  CONFIGURED RETAILERS
──────────────────────────────────────────────────────────────────────

1. Walmart              ✅ Enabled
   URL: https://www.walmart.com/search?q={query}
2. Costco               ✅ Enabled
   URL: https://www.costco.com/CatalogSearch?keyword={query}
3. Best Buy             ✅ Enabled
   URL: https://www.bestbuy.com/site/searchpage.jsp?st={query}
4. Target               ✅ Enabled
   URL: https://www.target.com/s?searchTerm={query}
5. Amazon               ✅ Enabled
   URL: https://www.amazon.com/s?k={query}

──────────────────────────────────────────────────────────────────────
  PERSONAL DISCOUNTS
──────────────────────────────────────────────────────────────────────

1. Target RedCard
   5% off all Target purchases
   5.0% off at: Target
```

### Example 3: Adding a New Retailer

```bash
python cli.py config add-retailer
```

Interactive prompt:
```
======================================================================
🛍️  PRICE COMPARISON AGENT
======================================================================

──────────────────────────────────────────────────────────────────────
  ADD NEW RETAILER
──────────────────────────────────────────────────────────────────────

Retailer name: NewEgg

Search URL template (use {query} as placeholder):
Example: https://www.example.com/search?q={query}
URL template: https://www.newegg.com/p/pl?d={query}

Enable this retailer? (y/n, default: y): y

✅ Successfully added NewEgg!
```

### Example 4: Adding a Personal Discount

```bash
python cli.py config add-discount
```

Interactive prompt:
```
======================================================================
🛍️  PRICE COMPARISON AGENT
======================================================================

──────────────────────────────────────────────────────────────────────
  ADD PERSONAL DISCOUNT
──────────────────────────────────────────────────────────────────────

Discount name (e.g., 'Target RedCard'): Best Buy Totaltech
Description: Best Buy Totaltech member discount
Discount percentage (e.g., 5 for 5%): 10

Available retailers:
1. Walmart
2. Costco
3. Best Buy
4. Target
5. Amazon

Applicable retailers (comma-separated names): Best Buy

✅ Successfully added Best Buy Totaltech!
```

## Tips

### Using with Different Products

The CLI works best with specific product names:

✅ **Good:**
- "Apple Watch Series 9 GPS 45mm"
- "Sony WH-1000XM5 Headphones"
- "Samsung Galaxy S24 Ultra"

❌ **Avoid:**
- "watch" (too generic)
- "phone" (too vague)

### Speeding Up Searches

To search fewer retailers (faster results):

1. Start interactive mode
2. Disable retailers you don't need:
   ```
   >>> config
   # Note the retailers you want to disable
   ```
3. Modify `app/config/retailers.py` and set `enabled=False`

Or create a custom configuration programmatically.

### Saving Custom Configurations

Currently, configurations are reset when the CLI restarts. To persist:

1. Modify `app/config/retailers.py` directly
2. Or save/load from JSON (future enhancement)

## Troubleshooting

### "No results found"

Possible causes:
- Product name too generic
- Retailer websites blocking requests
- Network connectivity issues
- OpenAI API rate limits

**Solution:** Try with a more specific product name or URL.

### OpenAI API Errors

Make sure:
1. `.env` file exists with valid `OPENAI_API_KEY`
2. You have credits in your OpenAI account
3. Network connectivity to OpenAI API

### Slow Performance

The agent searches multiple retailers sequentially. This is normal and can take 30-60 seconds depending on:
- Number of enabled retailers
- Network speed
- Retailer website response times

## Advanced Usage

### Scripting with CLI

You can use the CLI in shell scripts:

```bash
#!/bin/bash

# Compare multiple products
products=(
  "Apple Watch Series 9"
  "AirPods Pro 2"
  "iPad Air"
)

for product in "${products[@]}"; do
  echo "Comparing: $product"
  python cli.py compare name "$product" > "results_${product// /_}.txt"
done
```

### Redirecting Output

Save results to a file:
```bash
python cli.py compare name "Apple Watch" > apple_watch_prices.txt
```

### Integration with Other Tools

Pipe results to other commands:
```bash
python cli.py compare name "Apple Watch" | grep "BEST DEAL" -A 2
```

## Help

For help on any command:

```bash
python cli.py --help
python cli.py compare --help
python cli.py config --help
```

## Next Steps

- Use the API for programmatic access (see [README.md](README.md))
- Integrate with other applications
- Customize retailers and discounts for your needs
