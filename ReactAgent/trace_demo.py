import json
from datetime import datetime
from agent import react_agent, get_stock_price, get_exchange_rate

# Enable detailed tracing
class ReActTracer:
    def __init__(self):
        self.trace_log = []
        self.step = 0

    def log(self, phase, content):
        self.step += 1
        timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        entry = {
            "step": self.step,
            "time": timestamp,
            "phase": phase,
            "content": content
        }
        self.trace_log.append(entry)

        # Print formatted output
        if phase == "REASONING":
            print(f"\n{'='*60}")
            print(f"[{timestamp}] STEP {self.step}: REASONING")
            print(f"{'='*60}")
            print(f"💭 Thought: {content}")
        elif phase == "ACTION":
            print(f"\n[{timestamp}] STEP {self.step}: ACTION")
            print(f"🔧 Tool Call: {content}")
        elif phase == "OBSERVATION":
            print(f"\n[{timestamp}] STEP {self.step}: OBSERVATION")
            print(f"👁️  Result: {json.dumps(content, indent=2)}")
        elif phase == "SYNTHESIS":
            print(f"\n{'='*60}")
            print(f"[{timestamp}] STEP {self.step}: SYNTHESIS")
            print(f"{'='*60}")
            print(f"✅ Final Answer: {content}")

# Create tracer
tracer = ReActTracer()

# Query to process
query = "What's the price of Apple stock in Euros?"
print(f"USER QUERY: {query}")
print(f"{'='*60}")

# Simulate the ReAct loop with detailed tracing

# ITERATION 1: Reasoning about the query
tracer.log("REASONING",
    "User wants Apple stock price in Euros. This requires two pieces of information: "
    "1) Current Apple stock price (in USD), and 2) USD to EUR exchange rate. "
    "I'll start by getting the stock price.")

# ITERATION 2: First tool action - Get stock price
tracer.log("ACTION", "get_stock_price(symbol='AAPL')")
print("  Executing tool...")
stock_result = get_stock_price('AAPL')

# ITERATION 3: Observe stock price result
tracer.log("OBSERVATION", stock_result)

# ITERATION 4: Reasoning about next step
tracer.log("REASONING",
    f"Successfully retrieved Apple stock price: ${stock_result.get('price', 'N/A')} USD. "
    "Now I need to convert this to Euros. I'll call the exchange rate tool.")

# ITERATION 5: Second tool action - Get exchange rate
tracer.log("ACTION", "get_exchange_rate(currency_from='USD', currency_to='EUR')")
print("  Executing tool...")
exchange_result = get_exchange_rate('USD', 'EUR')

# ITERATION 6: Observe exchange rate result
tracer.log("OBSERVATION", exchange_result)

# ITERATION 7: Final reasoning and calculation
if 'price' in stock_result and 'rate' in exchange_result:
    eur_price = stock_result['price'] * exchange_result['rate']
    tracer.log("REASONING",
        f"Now I have both pieces of information. "
        f"Stock price: ${stock_result['price']} USD, Exchange rate: {exchange_result['rate']}. "
        f"Calculation: ${stock_result['price']} × {exchange_result['rate']} = €{eur_price:.2f}")

    # ITERATION 8: Synthesize final response
    tracer.log("SYNTHESIS",
        f"Apple (AAPL) stock is currently trading at ${stock_result['price']} USD, "
        f"which converts to approximately €{eur_price:.2f} EUR at the current exchange rate of {exchange_result['rate']}.")

# Print trace summary
print(f"\n{'='*60}")
print("TRACE SUMMARY")
print(f"{'='*60}")
print(f"Total steps: {tracer.step}")
print(f"Tools called: 2")
print(f"Reasoning steps: 3")
print(f"Pattern: Reason → Act → Observe → Reason → Act → Observe → Synthesize")