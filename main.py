import requests
import time
import schedule
import os
import json
import ollama

API_KEY = "2ff571195e50442984e546660418f39f"
LAST_FILE = "top10.json"

# -------------------------------
# Load last saved top-10 snapshot
# -------------------------------
def load_last():
    if not os.path.exists(LAST_FILE):
        return None
    try:
        with open(LAST_FILE, "r") as f:
            content = f.read().strip()
            if not content:
                return None
            return json.loads(content)
    except:
        return None

# -------------------------------
# Save new top-10 snapshot
# -------------------------------
def save_new(data):
    with open(LAST_FILE, "w") as f:
        json.dump(data, f, indent=2)

# -------------------------------
# Fetch top 10 cryptos
# -------------------------------
def get_top_10():
    url = "https://pro-api.coinmarketcap.com/v1/cryptocurrency/listings/latest"
    params = {
        "start": 1,
        "limit": 10,
        "convert": "USD"
    }
    headers = {
        "X-CMC_PRO_API_KEY": API_KEY,
        "Accept": "application/json"
    }

    try:
        response = requests.get(url, headers=headers, params=params, timeout=10)
        return response.json()
    except Exception as e:
        print("API error:", e)
        return None

# -------------------------------
# Extract only the data we need
# -------------------------------
def extract_top_10(data):
    coins = []

    for item in data["data"]:
        quote = item["quote"]["USD"]

        coins.append({
            "coin": item["symbol"],
            "name": item["name"],
            "price": quote["price"],
            "market_cap": quote["market_cap"],
            "volume_24h": quote["volume_24h"],
            "percent_change_24h": quote["percent_change_24h"]
        })

    return coins

# -------------------------------
# Build AI prompt for predictions
# -------------------------------
def build_ai_prompt(top10):
    return f"""
You are a crypto market analyst AI.

You are given the top 10 cryptocurrency data including:
- symbol
- name
- current price
- market cap
- 24h volume
- 24h percent change

Your task:
For each coin, estimate whether the short-term price direction is more likely to go UP or DOWN.

Rules:
- This is not financial advice.
- You are only estimating direction, not exact prices.
- Base your reasoning ONLY on the data provided.

Respond in this exact format:

COIN: <symbol>
DIRECTION: UP or DOWN
CONFIDENCE: <0-100>%
REASON: <one short sentence>
PERCENTAGE: <Your opinion about how much percent will it lose>
TIME: <And how long do you think it will take to decrease by x%?>
Here is the data:
{json.dumps(top10, indent=2)}

Your answer:
"""

# -------------------------------
# Local LLaMA (Ollama) AI engine
# -------------------------------
def ask_local_ai(prompt):
    response = ollama.chat(
        model="llama3:8b",   # or llama3, or phi3
        messages=[{"role": "user", "content": prompt}]
    )
    return response["message"]["content"]

# -------------------------------
# Main monitoring function
# -------------------------------
def check_website():
    print("\nChecking top 10 cryptos...")

    api_data = get_top_10()
    if api_data is None:
        return

    new_list = extract_top_10(api_data)
    old_list = load_last()

    if old_list is None:
        print("Saving initial top 10 data...")
        save_new(new_list)
        return

    # Build prompt and ask local AI
    prompt = build_ai_prompt(new_list)
    ai_output = ask_local_ai(prompt)

    print("\n--- LOCAL AI PREDICTIONS ---")
    print(ai_output)

    save_new(new_list)

# -------------------------------
# Scheduler loop
# -------------------------------
schedule.every(5).seconds.do(check_website)

print("Monitoring started...")

while True:
    schedule.run_pending()
    time.sleep(1)
