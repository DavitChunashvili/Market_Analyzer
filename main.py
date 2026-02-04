import requests
import hashlib
import time
import schedule
import difflib
import os
from plyer import notification
import re
from bs4 import BeautifulSoup
import json
from bs4 import BeautifulSoup


API_KEY="2ff571195e50442984e546660418f39f"
LAST_FILE= "top10.json"

def load_last():
    if not os.path.exists(LAST_FILE):
        return None
    try:
        with open(LAST_FILE,"r") as f:
            content = f.read().strip()
            if not content:
                return None
            return json.loads(content)
    except:
        return None

def save_new(data):
    with open(LAST_FILE,"w") as f:
        json.dump(data,f, indent=2)

def compare(old_list,new_list):
    changes = []
    for old,new in zip(old_list,new_list):
        if old["price"] != new["price"]:
            changes.append(format_coin(old,new))

    return changes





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

    

def format_coin(old, new):
    return (
        f"COIN: {new['coin']}\n"
        f"OLD_PRICE: ${old['price']}\n"
        f"NEW_PRICE: ${new['price']}\n"
        f"Market Cap: {new['market_cap']}\n"
        f"Volume 24h: {new['volume_24h']}\n"
        f"24h Change: {new['percent_change_24h']}%\n"
    )


def get_api_data():
    url = "https://pro-api.coinmarketcap.com/v1/cryptocurrency/quotes/latest"
    params = {
        "symbol": "ETH",
        "convert": "USD"
    }
    headers = {
        "X-CMC_PRO_API_KEY": API_KEY,
        "Accept": "application/json"
    }

    try:
        response = requests.get(url, headers=headers, params=params, timeout=10)
        data = response.json()
        return data
    except Exception as e:
        print("API error:", e)
        return None


def extract_relevant_info_from_api(data):
    try:
        coin = data["data"]["ETH"]["quote"]["USD"]

        price = coin["price"]
        change_24h = coin["percent_change_24h"]
        market_cap = coin["market_cap"]
        volume_24h = coin["volume_24h"]

        clean_text = (
            f"Price: {price}\n"
            f"Change 24h: {change_24h}%\n"
            f"Market Cap: {market_cap}\n"
            f"Volume 24h: {volume_24h}\n"
        )

        return clean_text

    except Exception as e:
        print("Parsing error:", e)
        return "Price: N/A\nChange 24h: N/A\nMarket Cap: N/A\nVolume 24h: N/A\n"





LAST_CONTENT_FILE = "last_page.txt"

def clean_raw_text(raw):
    cleaned = re.sub(r'"[a-zA-Z0-9_]+":','',raw)

    cleaned = cleaned.replace('{', '').replace('}','')

    cleaned = re.sub(r',\s*', '\n', cleaned)


    return cleaned.strip()

def extract_sentences(text):
    sentences = re.split(r'\. |\n',text)
    readable = [s.strip() for s in sentences if len(s.strip()) > 20]
    return readable

def summarize(sentences):
    summary = []
    for s in sentences:
        if "automated" in s.lower() or "network" in s.lower():
            summary.append(s)
        if "price" in s.lower() or "change" in s.lower():
            summary.append(s)
    return "\n".join(summary)

    
def convert_to_human_readable(raw):
    cleaned = clean_raw_text(raw)
    sentences = extract_sentences(cleaned)
    summary = summarize(sentences)
    return summary



def get_page_content(url):
    try:
        response = requests.get(url,timeout=7)
        return response.text
    except Exception as e:
        print("Error fetching page:", e)
        return None
    
def hash_content(content):
    return hashlib.md5(content.encode("utf-8")).hexdigest()

last_hash = None

def check_website():
    print("\nChecking top 10 crypto coins...")

    api_data = get_top_10()
    if api_data is None:
        return
    
    new_list = extract_top_10(api_data)
    old_list = load_last()

    if old_list is None:
        print("Saving initial top 10 data...")
        save_new(new_list)
        return
    changes = compare(old_list,new_list)

    if changes:
        print("\n--- CHANGES DETECTED ---")
        for c in changes:
            print(c)
            print("-" * 40)

        notify_change("Top 10 crypto prices changed!")
        save_new(new_list)
    else:
        print("No change detected")

def notify_change(url):
    notification.notify(
        title="Website Updated!",
        message=f"The website has changed:\n{url}",
        timeout=10
    )

def load_last_content():
    if not os.path.exists(LAST_CONTENT_FILE):
        return ""
    try:
        with open(LAST_CONTENT_FILE,"r",encoding="utf-8") as f:
            return f.read()
    except ValueError as ve:
        return ve

def save_new_content(content):
    with open(LAST_CONTENT_FILE,"w",encoding="utf-8") as f:
        f.write(content)


def show_diff(old,new):
    diff = difflib.unified_diff(
        old.splitlines(),
        new.splitlines(),
        fromfile="old",
        tofile="new",
        lineterm=""
    )
    return "\n".join(diff)


schedule.every(5).seconds.do(check_website)

print("Monitoring started...")

while True:
    schedule.run_pending()
    time.sleep(1)

    
