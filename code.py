# Stock Ticker v0.1

import time
import board
import displayio
import busio
import board
import terminalio
import adafruit_requests as requests

from adafruit_display_text import label
from adafruit_bitmap_font import bitmap_font
from os import getenv
from adafruit_esp32spi import adafruit_esp32spi
from digitalio import DigitalInOut
from adafruit_esp32spi.adafruit_esp32spi_wifimanager import WiFiManager
from adafruit_matrixportal.matrix import Matrix
from adafruit_display_text import label


ssid = getenv("CIRCUITPY_WIFI_SSID")
password = getenv("CIRCUITPY_WIFI_PASSWORD")

# WiFi credentials
WIFI_SSID = getenv("CIRCUITPY_WIFI_SSID")
WIFI_PASSWORD = getenv("CIRCUITPY_WIFI_PASSWORD")

# Alpha Vantage API key (free from https://www.alphavantage.co/support/#api-key)
API_KEY = getenv("APIKEY")
STOCK_SYMBOL = "ALAB"


# Colors
COLOR_GREEN = 0x00FF00
COLOR_RED = 0xFF0000
COLOR_WHITE = 0xFFFFFF

# Setup ESP32 WiFi
esp32_cs = DigitalInOut(board.ESP_CS)
esp32_ready = DigitalInOut(board.ESP_BUSY)
esp32_reset = DigitalInOut(board.ESP_RESET)

spi = board.SPI()
esp = adafruit_esp32spi.ESP_SPIcontrol(spi, esp32_cs, esp32_ready, esp32_reset)

# Setup WiFiManager
wifi = WiFiManager(esp, ssid, password)

wifi.connect()
print(f"Connected! IP: {esp.pretty_ip(esp.ip_address)}")

# Setup networking
#requests_session = requests.Session(wifi._wifi.socket)

# Setup display
matrix = Matrix()
font = terminalio.FONT
display = matrix.display
#text_area = label.Label(font, text=text)


#display = board.DISPLAY
group = displayio.Group()

# Load font (use built-in font or load a custom one)
#try:
#    font = bitmap_font.load_font("/fonts/Arial-12.bdf")
#except:
#    font = bitmap_font.load_font("/fonts/font5x8.bin")

# Create text labels
symbol_label = label.Label(font, text=STOCK_SYMBOL, color=COLOR_WHITE, x=2, y=5)
price_label = label.Label(font, text="$0.00", color=COLOR_WHITE, x=2, y=18)
change_label = label.Label(font, text="+0.00%", color=COLOR_GREEN, x=2, y=28)

group.append(symbol_label)
group.append(price_label)
group.append(change_label)

display.root_group = group

def get_stock_data():
    """Fetch stock data from Alpha Vantage API"""
    url = f"https://www.alphavantage.co/query?function=GLOBAL_QUOTE&symbol={STOCK_SYMBOL}&apikey={API_KEY}"
    
    try:
        response = wifi.get(url)
        data = response.json()
        response.close()
        
        if "Global Quote" in data:
            quote = data["Global Quote"]
            price = float(quote["05. price"])
            change_percent = float(quote["10. change percent"].replace("%", ""))
            
            return price, change_percent
        else:
            print("Error fetching data:", data)
            return None, None
            
    except Exception as e:
        print(f"Error: {e}")
        return None, None

# Main loop
last_update = 0
UPDATE_INTERVAL = 60  # Update every 60 seconds

while True:
    current_time = time.monotonic()
    
    if current_time - last_update > UPDATE_INTERVAL:
        print("Fetching stock data...")
        price, change_percent = get_stock_data()
        
        if price is not None:
            # Update price label
            price_label.text = f"${price:.2f}"
            
            # Update change label with color
            if change_percent >= 0:
                change_label.text = f"+{change_percent:.2f}%"
                change_label.color = COLOR_GREEN
            else:
                change_label.text = f"{change_percent:.2f}%"
                change_label.color = COLOR_RED
            
            print(f"{STOCK_SYMBOL}: ${price:.2f} ({change_percent:+.2f}%)")
        
        last_update = current_time
    
    time.sleep(1)