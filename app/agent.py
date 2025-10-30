from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from typing import List, Dict, Any
from app.tools.product_extractor import ProductExtractorTool
from app.tools.price_finder import PriceFinderTool
from app.tools.price_analyzer import PriceAnalyzerTool
from app.config.settings import settings
from app.config.retailers import ShoppingConfig, DEFAULT_CONFIG


class PriceComparisonAgent:
    """LangChain agent for price comparison across retailers"""

    def __init__(self, config: ShoppingConfig = None):
        self.config = config or DEFAULT_CONFIG
        self.llm = ChatOpenAI(
            model="gpt-4",
            temperature=0,
            api_key=settings.openai_api_key
        )

        # Initialize tools with configuration
        self.tools = [
            ProductExtractorTool(),
            PriceFinderTool(config=self.config),
            PriceAnalyzerTool()
        ]

        # Create agent prompt
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", self._get_system_prompt()),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ])

        # Create agent
        self.agent = create_openai_tools_agent(
            llm=self.llm,
            tools=self.tools,
            prompt=self.prompt
        )

        # Create agent executor
        self.agent_executor = AgentExecutor(
            agent=self.agent,
            tools=self.tools,
            verbose=True,
            handle_parsing_errors=True,
            max_iterations=15
        )

    def _get_system_prompt(self) -> str:
        """Generate system prompt with retailer configuration"""
        retailers_list = ", ".join([r.name for r in self.config.get_enabled_retailers()])
        discounts_info = ""

        if self.config.personal_discounts:
            discounts_info = "\n\nPersonal Discounts Available:\n"
            for discount in self.config.personal_discounts:
                applicable = ", ".join(discount.applicable_retailers)
                discounts_info += f"- {discount.name}: {discount.discount_percentage}% off at {applicable}\n"

        return f"""You are a helpful shopping assistant that helps users find the best prices for products across multiple retailers.

Your available retailers are: {retailers_list}
{discounts_info}

Your workflow should be:
1. Extract product details from the provided URL using the find_product_details tool
2. Search for the product at each enabled retailer using the find_prices_in_retailer tool
3. Analyze all the prices using the run_price_analysis tool
4. Present a clear summary with the best deal and recommendations

When searching retailers:
- Use the exact product name or model from the original product
- Search all enabled retailers systematically
- Note any personal discounts that apply

When analyzing prices:
- Consider both the base price and any promotional discounts
- Factor in personal discounts (like RedCard) for the final price
- Highlight the best overall deal
- Mention if prices are very close (within $5) so users can consider other factors

Be concise but thorough in your analysis. Focus on providing actionable information.
"""

    def compare_prices(self, product_url: str) -> Dict[str, Any]:
        """
        Compare prices for a product across all configured retailers

        Args:
            product_url: URL of the product to compare

        Returns:
            Dictionary containing comparison results and summary
        """
        input_text = f"Find the best price for the product at this URL: {product_url}"

        result = self.agent_executor.invoke({
            "input": input_text
        })

        return result

    def compare_prices_by_name(self, product_name: str) -> Dict[str, Any]:
        """
        Compare prices for a product by name across all configured retailers

        Args:
            product_name: Name of the product to search for

        Returns:
            Dictionary containing comparison results and summary
        """
        retailers_list = [r.name for r in self.config.get_enabled_retailers()]

        input_text = f"""Search for "{product_name}" at the following retailers: {', '.join(retailers_list)}
Then analyze and compare the prices to find the best deal."""

        result = self.agent_executor.invoke({
            "input": input_text
        })

        return result

    def update_config(self, new_config: ShoppingConfig):
        """Update the shopping configuration"""
        self.config = new_config
        # Update tools with new configuration
        self.tools = [
            ProductExtractorTool(),
            PriceFinderTool(config=self.config),
            PriceAnalyzerTool()
        ]
        # Recreate agent with updated tools
        self.agent = create_openai_tools_agent(
            llm=self.llm,
            tools=self.tools,
            prompt=self.prompt
        )
        self.agent_executor = AgentExecutor(
            agent=self.agent,
            tools=self.tools,
            verbose=True,
            handle_parsing_errors=True,
            max_iterations=15
        )
