from undetected_chromedriver import Chrome, ChromeOptions
import time
import os

# === SET CHROMIUM PATH ===
# Change this path to wherever your Chromium binary is located
CHROMIUM_PATH = "/usr/bin/chromium-browser"  # Linux example
# CHROMIUM_PATH = "C:\\Program Files\\Chromium\\chrome.exe"  # Windows example

# === CREATE OPTIONS ===
options = ChromeOptions()
options.binary_location = CHROMIUM_PATH

# (Optional) Add more stealth and speed options
options.add_argument("--no-first-run")
options.add_argument("--no-default-browser-check")
options.add_argument("--disable-blink-features=AutomationControlled")

# === LAUNCH CHROMIUM WITH OPTIONS ===
driver = Chrome(options=options)

# === VISIT WEBSITE ===
driver.get("https://chatgpt.com/")

time.sleep(10)

# === CLOSE BROWSER ===
driver.quit()
