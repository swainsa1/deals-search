"""
Example usage of the Price Comparison Agent

This script demonstrates how to use the agent programmatically
without going through the API.
"""

from app.agent import PriceComparisonAgent
from app.config.retailers import ShoppingConfig, RetailerConfig, PersonalDiscount

# Example 1: Using default configuration
def example_default_config():
    print("=== Example 1: Default Configuration ===\n")

    agent = PriceComparisonAgent()

    # Compare by URL
    result = agent.compare_prices(
        "https://www.apple.com/shop/buy-watch/apple-watch"
    )

    print(result['output'])
    print("\n" + "="*50 + "\n")


# Example 2: Custom configuration with additional discounts
def example_custom_config():
    print("=== Example 2: Custom Configuration ===\n")

    custom_config = ShoppingConfig(
        retailers=[
            RetailerConfig(
                name="Walmart",
                search_url_template="https://www.walmart.com/search?q={query}",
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
        ],
        personal_discounts=[
            PersonalDiscount(
                name="Target RedCard",
                description="5% off all Target purchases",
                discount_percentage=5.0,
                applicable_retailers=["Target"]
            ),
            PersonalDiscount(
                name="Best Buy Member",
                description="Best Buy Totaltech member discount",
                discount_percentage=10.0,
                applicable_retailers=["Best Buy"]
            )
        ]
    )

    agent = PriceComparisonAgent(config=custom_config)

    # Compare by product name
    result = agent.compare_prices_by_name("Apple Watch Series 9")

    print(result['output'])
    print("\n" + "="*50 + "\n")


# Example 3: Updating configuration dynamically
def example_dynamic_config():
    print("=== Example 3: Dynamic Configuration Update ===\n")

    agent = PriceComparisonAgent()

    # Start with default config
    print("Initial retailers:", [r.name for r in agent.config.retailers])

    # Add a new retailer
    new_retailer = RetailerConfig(
        name="NewEgg",
        search_url_template="https://www.newegg.com/p/pl?d={query}",
        enabled=True
    )

    agent.config.retailers.append(new_retailer)

    # Add a new discount
    new_discount = PersonalDiscount(
        name="Costco Executive",
        description="Costco Executive Member 2% cashback",
        discount_percentage=2.0,
        applicable_retailers=["Costco"]
    )

    agent.config.personal_discounts.append(new_discount)

    # Update the agent with new config
    agent.update_config(agent.config)

    print("Updated retailers:", [r.name for r in agent.config.retailers])
    print("Discounts:", [d.name for d in agent.config.personal_discounts])

    print("\n" + "="*50 + "\n")


# Example 4: Focused search (fewer retailers)
def example_focused_search():
    print("=== Example 4: Focused Search ===\n")

    # Only search electronics retailers
    electronics_config = ShoppingConfig(
        retailers=[
            RetailerConfig(
                name="Best Buy",
                search_url_template="https://www.bestbuy.com/site/searchpage.jsp?st={query}",
                enabled=True
            ),
            RetailerConfig(
                name="NewEgg",
                search_url_template="https://www.newegg.com/p/pl?d={query}",
                enabled=True
            ),
        ],
        personal_discounts=[]
    )

    agent = PriceComparisonAgent(config=electronics_config)

    result = agent.compare_prices_by_name("Sony WH-1000XM5 Headphones")

    print(result['output'])
    print("\n" + "="*50 + "\n")


if __name__ == "__main__":
    # Uncomment the examples you want to run

    # Note: These examples require a valid OPENAI_API_KEY in your .env file
    # and may make real web requests

    print("\nPrice Comparison Agent Examples")
    print("=" * 50)
    print("\nNote: Make sure you have:")
    print("1. Set OPENAI_API_KEY in .env file")
    print("2. Installed all requirements (pip install -r requirements.txt)")
    print("\n" + "="*50 + "\n")

    # example_default_config()
    # example_custom_config()
    # example_dynamic_config()
    # example_focused_search()

    print("\nUncomment the examples in the script to run them.")
