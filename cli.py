#!/usr/bin/env python3
"""
Command Line Interface for Price Comparison Agent

Usage:
    python cli.py compare url <product_url>
    python cli.py compare name <product_name>
    python cli.py config show
    python cli.py config add-retailer
    python cli.py config add-discount
    python cli.py interactive
"""

import argparse
import sys
import json
from typing import Optional
from app.agent import PriceComparisonAgent
from app.config.retailers import ShoppingConfig, RetailerConfig, PersonalDiscount, DEFAULT_CONFIG
from app.config.settings import settings


class PriceComparisonCLI:
    """Command line interface for price comparison"""

    def __init__(self):
        self.agent = PriceComparisonAgent(config=DEFAULT_CONFIG)
        self.config = DEFAULT_CONFIG

    def print_header(self):
        """Print CLI header"""
        print("\n" + "="*70)
        print("🛍️  PRICE COMPARISON AGENT")
        print("="*70 + "\n")

    def print_section(self, title: str):
        """Print section header"""
        print(f"\n{'─'*70}")
        print(f"  {title}")
        print(f"{'─'*70}\n")

    def compare_by_url(self, url: str):
        """Compare prices using product URL"""
        self.print_header()
        print(f"🔍 Searching for product: {url}\n")
        print("⏳ Please wait while I search across retailers...\n")

        try:
            result = self.agent.compare_prices(url)
            self.print_section("RESULTS")
            print(result.get('output', 'No results found'))
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            sys.exit(1)

    def compare_by_name(self, product_name: str):
        """Compare prices using product name"""
        self.print_header()
        print(f"🔍 Searching for: {product_name}\n")

        enabled_retailers = [r.name for r in self.config.get_enabled_retailers()]
        print(f"📍 Checking retailers: {', '.join(enabled_retailers)}\n")
        print("⏳ Please wait while I search...\n")

        try:
            result = self.agent.compare_prices_by_name(product_name)
            self.print_section("RESULTS")
            print(result.get('output', 'No results found'))
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            sys.exit(1)

    def show_config(self):
        """Display current configuration"""
        self.print_header()

        self.print_section("CONFIGURED RETAILERS")
        for i, retailer in enumerate(self.config.retailers, 1):
            status = "✅ Enabled" if retailer.enabled else "❌ Disabled"
            print(f"{i}. {retailer.name:20} {status}")
            print(f"   URL: {retailer.search_url_template}")

        if self.config.personal_discounts:
            self.print_section("PERSONAL DISCOUNTS")
            for i, discount in enumerate(self.config.personal_discounts, 1):
                retailers = ", ".join(discount.applicable_retailers)
                print(f"{i}. {discount.name}")
                print(f"   {discount.description}")
                print(f"   {discount.discount_percentage}% off at: {retailers}")
        else:
            self.print_section("PERSONAL DISCOUNTS")
            print("No personal discounts configured")

        print()

    def add_retailer_interactive(self):
        """Add a retailer interactively"""
        self.print_header()
        self.print_section("ADD NEW RETAILER")

        try:
            name = input("Retailer name: ").strip()
            if not name:
                print("❌ Retailer name is required")
                return

            print("\nSearch URL template (use {query} as placeholder):")
            print("Example: https://www.example.com/search?q={query}")
            url_template = input("URL template: ").strip()

            if "{query}" not in url_template:
                print("❌ URL template must contain {query} placeholder")
                return

            enabled_input = input("Enable this retailer? (y/n, default: y): ").strip().lower()
            enabled = enabled_input != 'n'

            new_retailer = RetailerConfig(
                name=name,
                search_url_template=url_template,
                enabled=enabled
            )

            self.config.retailers.append(new_retailer)
            self.agent.update_config(self.config)

            print(f"\n✅ Successfully added {name}!")

        except KeyboardInterrupt:
            print("\n\n❌ Cancelled")
            sys.exit(0)
        except Exception as e:
            print(f"\n❌ Error: {str(e)}")

    def add_discount_interactive(self):
        """Add a personal discount interactively"""
        self.print_header()
        self.print_section("ADD PERSONAL DISCOUNT")

        try:
            name = input("Discount name (e.g., 'Target RedCard'): ").strip()
            if not name:
                print("❌ Discount name is required")
                return

            description = input("Description: ").strip()
            if not description:
                print("❌ Description is required")
                return

            percentage_input = input("Discount percentage (e.g., 5 for 5%): ").strip()
            try:
                percentage = float(percentage_input)
                if percentage <= 0 or percentage >= 100:
                    print("❌ Percentage must be between 0 and 100")
                    return
            except ValueError:
                print("❌ Invalid percentage")
                return

            print("\nAvailable retailers:")
            for i, retailer in enumerate(self.config.retailers, 1):
                print(f"{i}. {retailer.name}")

            retailers_input = input("\nApplicable retailers (comma-separated names): ").strip()
            applicable_retailers = [r.strip() for r in retailers_input.split(",")]

            # Validate retailers
            valid_retailers = [r.name for r in self.config.retailers]
            for retailer in applicable_retailers:
                if retailer not in valid_retailers:
                    print(f"⚠️  Warning: '{retailer}' is not in configured retailers")

            new_discount = PersonalDiscount(
                name=name,
                description=description,
                discount_percentage=percentage,
                applicable_retailers=applicable_retailers
            )

            self.config.personal_discounts.append(new_discount)
            self.agent.update_config(self.config)

            print(f"\n✅ Successfully added {name}!")

        except KeyboardInterrupt:
            print("\n\n❌ Cancelled")
            sys.exit(0)
        except Exception as e:
            print(f"\n❌ Error: {str(e)}")

    def interactive_mode(self):
        """Run in interactive mode"""
        self.print_header()
        print("Welcome to interactive mode!")
        print("Type 'help' for available commands or 'quit' to exit.\n")

        while True:
            try:
                command = input(">>> ").strip()

                if not command:
                    continue

                if command.lower() in ['quit', 'exit', 'q']:
                    print("\nGoodbye! 👋\n")
                    break

                elif command.lower() == 'help':
                    self.print_interactive_help()

                elif command.lower().startswith('compare url '):
                    url = command[12:].strip()
                    self.compare_by_url(url)

                elif command.lower().startswith('compare name '):
                    name = command[13:].strip()
                    self.compare_by_name(name)

                elif command.lower() == 'config':
                    self.show_config()

                elif command.lower() == 'add retailer':
                    self.add_retailer_interactive()

                elif command.lower() == 'add discount':
                    self.add_discount_interactive()

                else:
                    print(f"❌ Unknown command: {command}")
                    print("Type 'help' for available commands\n")

            except KeyboardInterrupt:
                print("\n\nGoodbye! 👋\n")
                break
            except Exception as e:
                print(f"❌ Error: {str(e)}\n")

    def print_interactive_help(self):
        """Print help for interactive mode"""
        print("\n📖 Available Commands:")
        print("  compare url <url>      - Compare prices using product URL")
        print("  compare name <name>    - Compare prices using product name")
        print("  config                 - Show current configuration")
        print("  add retailer           - Add a new retailer")
        print("  add discount           - Add a personal discount")
        print("  help                   - Show this help message")
        print("  quit                   - Exit interactive mode")
        print("\nExamples:")
        print("  compare name Apple Watch Series 9")
        print("  compare url https://www.apple.com/shop/buy-watch/apple-watch")
        print()


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description="Price Comparison Agent - Find the best deals across retailers",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s compare url https://www.apple.com/shop/buy-watch/apple-watch
  %(prog)s compare name "Apple Watch Series 9"
  %(prog)s config show
  %(prog)s interactive
        """
    )

    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # Compare command
    compare_parser = subparsers.add_parser('compare', help='Compare product prices')
    compare_subparsers = compare_parser.add_subparsers(dest='compare_type')

    url_parser = compare_subparsers.add_parser('url', help='Compare by product URL')
    url_parser.add_argument('product_url', help='URL of the product')

    name_parser = compare_subparsers.add_parser('name', help='Compare by product name')
    name_parser.add_argument('product_name', nargs='+', help='Name of the product')

    # Config command
    config_parser = subparsers.add_parser('config', help='Manage configuration')
    config_subparsers = config_parser.add_subparsers(dest='config_action')

    config_subparsers.add_parser('show', help='Show current configuration')
    config_subparsers.add_parser('add-retailer', help='Add a new retailer')
    config_subparsers.add_parser('add-discount', help='Add a personal discount')

    # Interactive mode
    subparsers.add_parser('interactive', help='Run in interactive mode')

    args = parser.parse_args()

    # Initialize CLI
    cli = PriceComparisonCLI()

    # Handle commands
    if not args.command:
        parser.print_help()
        sys.exit(0)

    if args.command == 'compare':
        if args.compare_type == 'url':
            cli.compare_by_url(args.product_url)
        elif args.compare_type == 'name':
            product_name = ' '.join(args.product_name)
            cli.compare_by_name(product_name)
        else:
            compare_parser.print_help()

    elif args.command == 'config':
        if args.config_action == 'show':
            cli.show_config()
        elif args.config_action == 'add-retailer':
            cli.add_retailer_interactive()
        elif args.config_action == 'add-discount':
            cli.add_discount_interactive()
        else:
            config_parser.print_help()

    elif args.command == 'interactive':
        cli.interactive_mode()


if __name__ == '__main__':
    main()
