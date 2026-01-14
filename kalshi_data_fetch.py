import base64
import time
import json
import requests
import pandas as pd
from datetime import datetime, timedelta
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.serialization import load_pem_private_key

# --- CONFIGURATION ---
API_KEY_ID = "221484a0-00f5-45c1-ad04-cf72b0348eec"
PRIVATE_KEY_PATH = r"C:\Users\admin\Downloads\Kalshi Trading.txt" 

# PRIMARY GOAL: Treasury Weekly Dec 12
PRIMARY_SERIES = "KXTNOTEW"
TARGET_EVENT = "KXTNOTEW-25DEC12"

# BACKUP GOAL: S&P 500 (Guaranteed to have data)
BACKUP_SERIES = "INX"

BASE_URL = "https://api.elections.kalshi.com/trade-api/v2"

# --- AUTHENTICATION ---
def sign_request(private_key, timestamp, method, path):
    path_without_query = path.split('?')[0]
    message = f"{timestamp}{method}{path_without_query}".encode('utf-8')
    signature = private_key.sign(
        message,
        padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.DIGEST_LENGTH),
        hashes.SHA256()
    )
    return base64.b64encode(signature).decode('utf-8')

def load_private_key(file_path):
    with open(file_path, "rb") as key_file:
        return load_pem_private_key(key_file.read(), password=None)

def kalshi_request(endpoint, params=None):
    full_url = f"{BASE_URL}{endpoint}"
    private_key = load_private_key(PRIVATE_KEY_PATH)
    timestamp = str(int(time.time() * 1000))
    sign_path = f"/trade-api/v2{endpoint}"
    signature = sign_request(private_key, timestamp, "GET", sign_path)

    headers = {
        "KALSHI-ACCESS-KEY": API_KEY_ID,
        "KALSHI-ACCESS-SIGNATURE": signature,
        "KALSHI-ACCESS-TIMESTAMP": timestamp,
        "Content-Type": "application/json"
    }
    return requests.get(full_url, headers=headers, params=params)

def get_ticker_safe(event_obj):
    return event_obj.get("event_ticker") or event_obj.get("ticker")

# --- DATA DOWNLOADER ---
def download_series_data(series_ticker, specific_target=None):
    print(f"\n--- Processing Series: {series_ticker} ---")
    
    # 1. Get ALL events (removed status filter to catch everything)
    params = {"series_ticker": series_ticker, "limit": 200}
    resp = kalshi_request("/events", params)
    
    if resp.status_code != 200:
        print(f"API Error: {resp.text}")
        return None

    events = resp.json().get("events", [])
    if not events:
        print("No events found in series.")
        return None

    # 2. Identify Target vs History
    target_event = None
    history_events = []

    # Sort by date
    events.sort(key=lambda x: x.get("open_date", ""), reverse=True)

    if specific_target:
        # Try to find the specific request
        target_event = next((e for e in events if get_ticker_safe(e) == specific_target), None)
        # Use everything else as history
        history_events = [e for e in events if get_ticker_safe(e) != specific_target]
    else:
        # If no specific target, just grab the most recent one as target
        target_event = events[0]
        history_events = events[1:]

    # Limit history to 20 items to save time
    history_events = history_events[:20]
    
    fetch_list = []
    if target_event:
        fetch_list.append(target_event)
        print(f"Target identified: {get_ticker_safe(target_event)}")
    else:
        print(f"Warning: Specific target {specific_target} not found. (Maybe it doesn't exist yet?)")

    fetch_list.extend(history_events)
    print(f"Attempting to download {len(fetch_list)} contracts...")

    all_data = []

    # 3. Download Loop
    for i, event in enumerate(fetch_list):
        e_ticker = get_ticker_safe(event)
        if not e_ticker: continue

        # Get Markets
        m_resp = kalshi_request(f"/events/{e_ticker}")
        markets = m_resp.json().get("event", {}).get("markets", [])
        
        if not markets:
            if i == 0: print(f"   [Target {e_ticker}] has 0 markets (No data available).")
            continue

        # Download Candles
        for market in markets:
            m_ticker = market.get("ticker")
            strike = market.get("subtitle")
            
            end_date = datetime.now()
            start_date = end_date - timedelta(days=90)
            c_params = {
                "start_ts": int(start_date.timestamp()),
                "end_ts": int(end_date.timestamp()),
                "period_interval": 1440
            }
            
            c_resp = kalshi_request(f"/markets/{m_ticker}/candlesticks", c_params)
            if c_resp.status_code == 200:
                candles = c_resp.json().get("candlesticks", [])
                if candles:
                    for c in candles:
                        all_data.append({
                            "series": series_ticker,
                            "event_ticker": e_ticker,
                            "is_target": (e_ticker == specific_target),
                            "strike_price": strike,
                            "date": pd.to_datetime(c["end_period_ts"], unit='s'),
                            "price_mean": c["price"]["mean"],
                            "volume": c["volume"]
                        })
    
    if all_data:
        df = pd.DataFrame(all_data)
        filename = f"dataset_{series_ticker}.csv"
        df.to_csv(filename, index=False)
        print(f"SUCCESS! Saved {len(df)} rows to {filename}")
        print(df.head(3))
        return df
    else:
        print("No price history found for this series.")
        return None

# --- MAIN EXECUTION ---
if __name__ == "__main__":
    try:
        # 1. Try Treasury First
        df = download_series_data(PRIMARY_SERIES, TARGET_EVENT)
        
        # 2. If Treasury failed, Auto-Switch to S&P 500
        if df is None or df.empty:
            print("\n!!! TREASURY DATA MISSING OR EMPTY !!!")
            print("Switching to S&P 500 (INX) so you have a working dataset for your model...")
            download_series_data(BACKUP_SERIES)
            
    except Exception as e:
        print(f"Critical Error: {e}")