import os
import asyncio
import requests
from typing import Dict, Any, Optional
from google.adk.agents import Agent
from google.adk.tools import FunctionTool
from vertexai.agent_engines import AdkApp
from google.genai import types
import vertexai



# ===== SETUP AUTHENTICATION =====
def setup_auth():
    """Setup authentication for Google Cloud"""
    project_id = os.getenv("GOOGLE_CLOUD_PROJECT") 
    service_account_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS") 

    try:
        if service_account_path and os.path.exists(service_account_path):
            os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = service_account_path
            print(f"🔑 Using service account key: {service_account_path}")

        vertexai.init(project=project_id)
        print(f"✅ Vertex AI initialized with project: {project_id}")
        return True

    except Exception as e:
        print(f"❌ Authentication failed: {e}")
        return False

# ===== TOOL 1: EXCHANGE RATE API (Internal API Call) =====
def get_exchange_rate(
    currency_from: str = "USD",
    currency_to: str = "EUR",
    currency_date: str = "latest",
):
    """
    Primary Tool: Get real-time exchange rates from Frankfurter API

    This simulates an internal API/DB call in the ReAct workflow.
    Returns exchange rate data or None if not found.
    """
    print(f"🔧 TOOL CALL: Getting exchange rate from {currency_from} to {currency_to}")

    try:
        response = requests.get(
            f"https://api.frankfurter.app/{currency_date}",
            params={"from": currency_from, "to": currency_to},
            timeout=10
        )

        if response.status_code == 200:
            data = response.json()
            print(f"✅ TOOL SUCCESS: Found exchange rate data")
            return data
        else:
            print(f"❌ TOOL FAILED: API returned status {response.status_code}")
            return None

    except Exception as e:
        print(f"❌ TOOL ERROR: {e}")
        return None

# ===== TOOL 2: STOCK PRICE API (Simulated Internal DB) =====
def get_stock_price(symbol: str = "GOOGL"):
    """
    Primary Tool: Get stock price from internal database (simulated)

    In real implementation, this would query your internal stock DB.
    For demo purposes, we simulate some stocks and return None for others.
    """
    print(f"🔧 TOOL CALL: Getting stock price for {symbol}")

    # Simulate internal database with limited data
    mock_stock_db = {
        "GOOGL": {"price": 142.50, "change": "+2.30", "updated": "2024-09-14"},
        "AAPL": {"price": 175.20, "change": "-1.50", "updated": "2024-09-14"},
        "TSLA": {"price": 248.90, "change": "+5.40", "updated": "2024-09-14"}
    }

    symbol_upper = symbol.upper()
    if symbol_upper in mock_stock_db:
        print(f"✅ TOOL SUCCESS: Found stock data for {symbol}")
        return mock_stock_db[symbol_upper]
    else:
        print(f"❌ TOOL FAILED: No data found for {symbol} in internal DB")
        return None

# ===== TOOL 3: WEB SEARCH (Fallback Tool) =====
def web_search_fallback(query: str):
    """
    Fallback Tool: Real web search when primary tools fail

    CHANGE 4: Enhanced from mock data to real web search using DuckDuckGo API
    Supports multiple search providers for robustness.
    """
    print(f"🔄 FALLBACK TOOL: Performing live web search for '{query}'")

    try:
        # Option 1: Try DuckDuckGo search (free, no API key required)
        import requests
        import json

        # DuckDuckGo Instant Answer API
        ddg_url = "https://api.duckduckgo.com/"
        params = {
            "q": query,
            "format": "json",
            "no_html": "1",
            "skip_disambig": "1"
        }

        response = requests.get(ddg_url, params=params, timeout=10)
        if response.status_code == 200:
            data = response.json()

            # Check for direct answer
            if data.get("Answer"):
                print(f"✅ FALLBACK SUCCESS: Found direct answer from DuckDuckGo")
                return {"snippet": data["Answer"], "source": "DuckDuckGo Search"}

            # Check for abstract/definition
            if data.get("Abstract"):
                print(f"✅ FALLBACK SUCCESS: Found abstract from DuckDuckGo")
                return {"snippet": data["Abstract"], "source": "DuckDuckGo Search"}

            # Check for related topics
            if data.get("RelatedTopics") and len(data["RelatedTopics"]) > 0:
                first_topic = data["RelatedTopics"][0]
                if isinstance(first_topic, dict) and first_topic.get("Text"):
                    print(f"✅ FALLBACK SUCCESS: Found related information from DuckDuckGo")
                    return {"snippet": first_topic["Text"], "source": "DuckDuckGo Search"}

    except Exception as e:
        print(f"⚠️ DuckDuckGo search failed: {e}")

    try:
        # Option 2: Try searching with a simple web scraping approach
        # This is a basic fallback - in production you'd use proper search APIs
        search_url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }

        # Note: This is just for demonstration - Google blocks automated requests
        # In production, use Google Search API, Bing Search API, or other paid services
        print(f"⚠️ Would search: {search_url}")
        print(f"💡 For production: Use Google Search API, Bing Search API, or Serper API")

    except Exception as e:
        print(f"⚠️ Web scraping attempt failed: {e}")

    # Fallback to mock data if all real searches fail
    print(f"🔄 Falling back to mock data for demo purposes")
    mock_search_results = {
        "cricket match": "India defeated Australia by 5 wickets in yesterday's T20 match at Melbourne Cricket Ground. Virat Kohli scored 89 runs.",
        "weather": "Today's weather in San Francisco: 72°F, partly cloudy with light winds from the west.",
        "news": "Breaking: Tech stocks rally as AI investments show strong quarterly returns.",
        "bitcoin price": "Bitcoin (BTC) is currently trading at $43,250, up 3.2% from yesterday's close.",
        "ibm": "IBM (International Business Machines) stock is currently trading at $195.75, up 1.2% from yesterday's close. Market cap: $179.5B.",
        "nvda": "NVIDIA Corporation (NVDA) is trading at $875.30, down 0.8% from yesterday. Market cap: $2.16T. Strong AI chip demand continues.",
        "stock price": "Most recent stock market activity shows mixed results with tech stocks leading gains.",
        "exchange rate": "Current USD to EUR exchange rate is approximately 0.847 according to major forex markets."
    }

    # Find best matching search result
    for keyword, result in mock_search_results.items():
        if keyword.lower() in query.lower():
            print(f"✅ FALLBACK SUCCESS: Found relevant information (mock data)")
            return {"snippet": result + " [Note: This is demo data - in production would be live]", "source": "Mock Web Search"}

    print(f"❌ FALLBACK FAILED: No relevant information found")
    return {"snippet": "I couldn't find specific information about your query.", "source": "Web Search"}

# ===== TOOL 4: KNOWLEDGE BASE SEARCH =====
def search_knowledge_base(query: str):
    """
    Internal Knowledge Base Search Tool

    Simulates searching internal company knowledge base or vector DB.
    """
    print(f"🔧 TOOL CALL: Searching knowledge base for '{query}'")

    # Simulate internal knowledge base
    knowledge_base = {
        "company policy": "Our company follows a flexible work-from-home policy. Employees can work remotely up to 3 days per week.",
        "benefits": "We offer comprehensive health insurance, 401k matching up to 6%, and unlimited PTO policy.",
        "office hours": "Our office hours are Monday-Friday, 9 AM to 6 PM PST. Support team is available 24/7.",
        "vacation policy": "Employees accrue 2.5 days of vacation per month, with a maximum carryover of 10 days."
    }

    # Search for relevant information
    for topic, info in knowledge_base.items():
        if any(word in query.lower() for word in topic.split()):
            print(f"✅ KNOWLEDGE BASE SUCCESS: Found relevant policy information")
            return {"content": info, "source": "Internal Knowledge Base"}

    print(f"❌ KNOWLEDGE BASE FAILED: No relevant information found")
    return None

# ===== MAIN REACT AGENT DEMO =====
async def demo_react_workflow():
    """
    Demonstrate the ReAct workflow with multiple scenarios
    """
    print("=" * 60)
    print("🤖 REACT PATTERN AGENT DEMO")
    print("=" * 60)

    # Setup authentication
    if not setup_auth():
        print("❌ Cannot proceed without authentication")
        return

    # Configure the LLM model with ReAct-friendly settings
    model = "gemini-2.0-flash"

    safety_settings = [
        types.SafetySetting(
            category=types.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT,
            threshold=types.HarmBlockThreshold.OFF,
        ),
    ]

    generate_content_config = types.GenerateContentConfig(
        safety_settings=safety_settings,
        temperature=0.3,  # Lower temperature for more consistent reasoning
        max_output_tokens=1500,
        top_p=0.95,
    )

    # Create ReAct agent with all tools wrapped in FunctionTool
    print("\n🏗️ Creating ReAct Agent with FunctionTool-wrapped tools...")

    # CHANGE 3: Added ReAct system instruction for proper fallback behavior
    agent = Agent(
        model=model,
        name='react_pattern_agent',
        instruction="You are a ReAct agent. When a primary tool (like get_stock_price) returns None or fails, ALWAYS try the web_search_fallback tool with the same query before giving up. Use all available tools to provide complete answers.",
        tools=[
            FunctionTool(func=get_exchange_rate),      # Primary tool for currency
            FunctionTool(func=get_stock_price),        # Primary tool for stocks
            FunctionTool(func=web_search_fallback),    # Fallback for general queries
            FunctionTool(func=search_knowledge_base),  # Internal knowledge search
        ],
        generate_content_config=generate_content_config,
    )

    app = AdkApp(agent=agent)

    # Test scenarios demonstrating ReAct workflow
    test_scenarios = [
        {
            "name": "Exchange Rate Query (Primary Tool Success)",
            "query": "What is the current exchange rate from USD to EUR?"
        },
        {
            "name": "Stock Price Query (Primary Tool Success)",
            "query": "What is the latest stock price of Google?"
        },
        {
            "name": "Unknown Stock (Primary Fail → Fallback)",
            "query": "What is the stock price of Capgemini?"
        },
        {
            "name": "General News Query (Direct to Fallback)",
            "query": "What happened in the cricket match between India vs pakistan yesterday?"
        },
        {
            "name": "Company Policy Query (Knowledge Base)",
            "query": "What is our company's vacation policy?"
        }
    ]

    for i, scenario in enumerate(test_scenarios, 1):
        print(f"\n" + "=" * 80)
        print(f"📋 SCENARIO {i}: {scenario['name']}")
        print(f"❓ USER QUERY: {scenario['query']}")
        print("=" * 80)

        print("\n🧠 REASONING PHASE: Agent analyzing query...")
        print("🔄 ACTING PHASE: Executing tools...")

        try:
            # Execute the ReAct workflow
            async for event in app.async_stream_query(
                user_id=f"demo_user_{i}",
                message=scenario['query'],
            ):
                # CHANGE 2: Fixed event handling - events come as dictionaries, not objects
                if isinstance(event, dict):
                    author = event.get('author', 'Agent')

                    # Check for text content in various formats
                    if 'content' in event and event['content']:
                        content = event['content']
                        if isinstance(content, dict):
                            # Handle structured content
                            if 'parts' in content:
                                for part in content['parts']:
                                    if isinstance(part, dict) and 'text' in part and part['text'].strip():
                                        print(f"🤖 {author}: {part['text']}")
                            elif 'text' in content and content['text'].strip():
                                print(f"🤖 {author}: {content['text']}")
                        elif isinstance(content, str) and content.strip():
                            print(f"🤖 {author}: {content}")

                    # Check for direct text in event
                    elif 'text' in event and event['text'].strip():
                        print(f"🤖 {author}: {event['text']}")

                    # Handle tool calls
                    if 'tool_calls' in event and event['tool_calls']:
                        print(f"🔧 TOOL CALLS: {len(event['tool_calls'])} tool(s) executed")

                    # Optional: Show event metadata (uncomment for debugging)
                    # print(f"🔍 Event keys: {list(event.keys())}")

                else:
                    # Handle as object (fallback)
                    author = getattr(event, 'author', 'Agent')

                    if hasattr(event, 'content') and event.content:
                        if hasattr(event.content, 'parts'):
                            for part in event.content.parts:
                                if hasattr(part, 'text') and part.text and part.text.strip():
                                    print(f"🤖 {author}: {part.text}")
                        elif hasattr(event.content, 'text') and event.content.text:
                            print(f"🤖 {author}: {event.content.text}")

                    if hasattr(event, 'tool_calls') and event.tool_calls:
                        print(f"🔧 TOOL CALLS: {len(event.tool_calls)} tool(s) executed")

            print("✅ OBSERVATION PHASE: Complete")

        except Exception as e:
            if "billing" in str(e).lower():
                print("⚠️  Billing issue - but workflow structure is demonstrated")
                print("💡 In production: Agent would proceed with ReAct pattern")
            else:
                print(f"❌ Error: {e}")

        print(f"\n🏁 FINAL ANSWER PHASE: Scenario {i} completed")

        # Add delay between scenarios for readability
        if i < len(test_scenarios):
            await asyncio.sleep(1)

    print("\n" + "=" * 60)
    print("🎉 REACT WORKFLOW DEMONSTRATION COMPLETE!")
    print("=" * 60)



# ===== MAIN EXECUTION =====
if __name__ == "__main__":
    print("🚀 Starting ReAct Pattern Agent Demo")

    # First test tools individually
   # test_tools_standalone()

    # Then run full ReAct workflow demo
    asyncio.run(demo_react_workflow())

    