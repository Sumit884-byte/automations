import pywhatkit
import time
from datetime import datetime

# --- CONFIGURATION ---
target_date = "2025-07-08"
send_hour = 16   # 24-hour format (2:00 PM)
send_minute = 34
phone_number = "+919836538521"
message = "Happy Birthday! 🎉"

# --- CONTROL FLAG ---
message_scheduled = False

print("⏳ Waiting for the target date...")

# --- INFINITE LOOP ---
while True:
    now = datetime.now()
    today = now.strftime("%Y-%m-%d")
    
    if today == target_date and not message_scheduled:
        print(f"✅ Date matched: {today}. Message scheduled for {send_hour:02d}:{send_minute:02d}")
        pywhatkit.sendwhatmsg(phone_number, message, send_hour, send_minute)
        message_scheduled = True  # So it doesn't resend on every loop
    elif today != target_date:
        message_scheduled = False  # Reset flag if date changes (for future reuse)
    
    time.sleep(30)  # Check every 30 seconds

