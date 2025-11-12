# crypto_tracker.py - Cryptocurrency Price Tracker

import time
import pandas as pd
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service

class CryptocurrencyPriceTracker:
    def __init__(self, headless=True):
        self.headless = headless
        self.driver = None
        self.csv_file = "crypto_data.csv"
        self.setup_driver()
        
    def setup_driver(self):
        print("🚀 Starting Cryptocurrency Tracker...")
        chrome_options = Options()
        if self.headless:
            chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        
    def scrape_crypto_data(self):
        print("📡 Connecting to CoinMarketCap...")
        self.driver.get("https://coinmarketcap.com/")
        
        WebDriverWait(self.driver, 15).until(
            EC.presence_of_element_located((By.TAG_NAME, "table"))
        )
        time.sleep(3)
        
        crypto_data = []
        rows = self.driver.find_elements(By.TAG_NAME, "tr")[1:11]  # Changed from 1:6 to 1:11 for 10 records
        
        for i, row in enumerate(rows):
            try:
                cells = row.find_elements(By.TAG_NAME, "td")
                if len(cells) >= 8:
                    name = cells[2].text.split('\n')[0] if '\n' in cells[2].text else cells[2].text
                    price = cells[3].text.replace('$', '').replace(',', '')
                    change = cells[4].text.replace('%', '')
                    market_cap = cells[7].text.replace('$', '').replace(',', '')
                    
                    crypto_info = {
                        'Timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        'Rank': i + 1,
                        'Name': name,
                        'Price': float(price) if price.replace('.', '').replace('-', '').isdigit() else 0,
                        '24h_Change': float(change) if change.replace('.', '').replace('-', '').isdigit() else 0,
                        'Market_Cap': market_cap
                    }
                    crypto_data.append(crypto_info)
                    print(f"✅ {crypto_info['Rank']}. {crypto_info['Name']}: ${crypto_info['Price']}")
                    
            except Exception as e:
                print(f"❌ Error with row {i+1}: {e}")
                continue
                
        return crypto_data
    
    def save_to_csv(self, data):
        if not data:
            print("❌ No data to save")
            return False
            
        df = pd.DataFrame(data)
        file_exists = pd.io.common.file_exists(self.csv_file)
        
        df.to_csv(self.csv_file, mode='a' if file_exists else 'w', 
                 header=not file_exists, index=False)
        
        action = "Updated" if file_exists else "Created"
        print(f"💾 {action} {self.csv_file} with {len(data)} records")
        return True
    
    def display_data(self, data):
        print("\n" + "="*80)
        print(f"{'CRYPTOCURRENCY PRICES - TOP 10':^80}")
        print("="*80)
        print(f"{'Rank':<4} {'Name':<15} {'Price ($)':<15} {'24h Change':<15} {'Market Cap':<20}")
        print("-"*80)
        
        for crypto in data:
            change_icon = "🟢" if crypto['24h_Change'] > 0 else "🔴"
            # Format market cap for better display
            market_cap_display = crypto['Market_Cap']
            if len(market_cap_display) > 15:
                market_cap_display = market_cap_display[:15] + "..."
                
            print(f"{crypto['Rank']:<4} {crypto['Name']:<15} ${crypto['Price']:<14.2f} "
                  f"{change_icon} {crypto['24h_Change']:>7.2f}%    {market_cap_display:<20}")
        print("="*80)
    
    def close(self):
        if self.driver:
            self.driver.quit()
            print("🔚 Browser closed")

def main():
    tracker = None
    try:
        tracker = CryptocurrencyPriceTracker(headless=True)
        crypto_data = tracker.scrape_crypto_data()
        
        if crypto_data:
            tracker.display_data(crypto_data)
            tracker.save_to_csv(crypto_data)
            
            print(f"\n📊 Summary:")
            print(f"   • Total cryptocurrencies tracked: {len(crypto_data)}")
            print(f"   • Data saved to: {tracker.csv_file}")
            print(f"   • Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            
            # Additional statistics
            positive_changes = sum(1 for crypto in crypto_data if crypto['24h_Change'] > 0)
            negative_changes = sum(1 for crypto in crypto_data if crypto['24h_Change'] < 0)
            print(f"   • Gainers: {positive_changes} | Losers: {negative_changes}")
            
        else:
            print("❌ Failed to scrape data")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        
    finally:
        if tracker:
            tracker.close()

if __name__ == "__main__":
    main()