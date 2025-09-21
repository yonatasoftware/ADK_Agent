from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm
import requests
import json

# ===== TOOL 1: EXCHANGE RATE API =====
def get_exchange_rate(currency_from: str = "USD", currency_to: str = "EUR"):
    """Get real-time exchange rates from Frankfurter API"""
    print(f"[Tool] get_exchange_rate called: {currency_from} to {currency_to}")

    try:
        response = requests.get(
            f"https://api.frankfurter.app/latest",
            params={"from": currency_from, "to": currency_to},
            timeout=10
        )

        if response.status_code == 200:
            data = response.json()
            rate = data.get("rates", {}).get(currency_to, "Rate not available")
            print(f"[Tool Result] Exchange rate: {rate}")
            return {"rate": rate, "from": currency_from, "to": currency_to}
        else:
            print(f"[Tool Error] API returned status {response.status_code}")
            return {"error": f"API error: {response.status_code}"}

    except Exception as e:
        print(f"[Tool Error] {e}")
        return {"error": str(e)}

# ===== TOOL 2: STOCK PRICE API (Mock) =====
def get_stock_price(symbol: str = "GOOGL"):
    """Get stock price from simulated database"""
    print(f"[Tool] get_stock_price called with symbol: {symbol}")

    # Mock stock database
    mock_stocks = {
        "GOOGL": {"price": 142.50, "change": "+2.30"},
        "AAPL": {"price": 175.20, "change": "-1.50"},
        "TSLA": {"price": 248.90, "change": "+5.40"},
        "MSFT": {"price": 378.85, "change": "+1.20"},
        "AMZN": {"price": 145.30, "change": "-0.80"}
    }

    symbol_upper = symbol.upper()
    if symbol_upper in mock_stocks:
        result = mock_stocks[symbol_upper]
        print(f"[Tool Result] Stock price: ${result['price']}")
        return {"symbol": symbol, "price": result["price"], "change": result["change"]}
    else:
        print(f"[Tool Error] Stock {symbol} not found")
        return {"error": f"Stock {symbol} not found in database"}

# ===== TOOL 3: WEB SEARCH FALLBACK =====
def web_search_fallback(query: str):
    """Fallback web search tool with mock data"""
    print(f"[Tool] web_search_fallback called with query: '{query}'")

    # Mock search results for common queries
    mock_results = {
        "cricket": "India won the recent T20 match against Australia by 6 wickets.",
        "weather": "Today's weather is sunny with 75°F temperature.",
        "news": "Tech stocks are showing positive momentum this week.",
        "bitcoin": "Bitcoin is currently trading at $43,500, up 2.1% today.",
        "company policy": "Our company offers flexible work arrangements and comprehensive benefits."
    }

    # Find relevant mock result
    for keyword, result in mock_results.items():
        if keyword.lower() in query.lower():
            print(f"[Tool Result] Found relevant information")
            return {"query": query, "result": result, "source": "Web Search"}

    print(f"[Tool Result] No specific information found")
    return {"query": query, "result": "I couldn't find specific information about that topic.", "source": "Web Search"}

# ===== TOOL 4: KNOWLEDGE BASE =====
def search_knowledge_base(query: str):
    """Search internal knowledge base"""
    print(f"[Tool] search_knowledge_base called with query: '{query}'")

    knowledge_base = {
        "vacation": "Employees get 15 days vacation per year, accruing monthly.",
        "benefits": "We offer health insurance, dental, 401k matching, and flexible PTO.",
        "remote work": "Employees can work remotely up to 3 days per week.",
        "office hours": "Office hours are 9 AM to 6 PM, Monday through Friday."
    }

    for topic, info in knowledge_base.items():
        if topic in query.lower():
            print(f"[Tool Result] Found knowledge base entry")
            return {"topic": topic, "information": info, "source": "Knowledge Base"}

    print(f"[Tool Result] No knowledge base entry found")
    return {"error": "No information found in knowledge base"}

# ReAct instruction for multi-tool agent
react_instruction = """You are a helpful ReAct assistant with multiple capabilities.

Available tools:
1. get_exchange_rate - Get currency exchange rates
2. get_stock_price - Get stock prices for major companies
3. web_search_fallback - Search for general information
4. search_knowledge_base - Search company policies and info

Follow ReAct pattern:
1. Think about what the user needs
2. Choose the appropriate tool
3. Use the tool to get information
4. If a tool fails or doesn't have data, try web_search_fallback
5. Provide a helpful response based on the results

Be concise and helpful. Show your reasoning when useful."""

# Create the ReAct agent
react_agent = Agent(
    name="multi_tool_react_agent",
    description="ReAct agent with exchange rates, stocks, search, and knowledge base",
    instruction=react_instruction,
    model=LiteLlm(model="ollama_chat/llama3.2"),  # Use your working Ollama model
    tools=[
        get_exchange_rate,
        get_stock_price,
        web_search_fallback,
        search_knowledge_base
    ],
)

# Root agent (required for adk web)
root_agent = react_agent