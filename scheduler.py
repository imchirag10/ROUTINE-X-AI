import time
import sqlite3
from datetime import datetime
from database import DB_FILE, init_db

def persistent_clock_loop():
    """Runs an infinite hardware loop tracking database routine executions."""
    print("🚀 [BACKGROUND SCHEDULER]: Standalone automation clock daemon initialized.")
    init_db()
    
    last_checked_minute = ""

    while True:
        current_time = datetime.now().strftime("%H:%M")
        
        # Only check the database once per minute to prevent system lag
        if current_time != last_checked_minute:
            print(f"[Cron Heartbeat]: Scanning routine entries at {current_time}...")
            
            try:
                with sqlite3.connect(DB_FILE) as conn:
                    cursor = conn.cursor()
                    cursor.execute(
                        "SELECT task_name FROM schedule WHERE trigger_time = ? AND is_active = 1", 
                        (current_time,)
                    )
                    tasks = cursor.fetchall()
                    
                    for task in tasks:
                        print(f"\n🔥 [CRON ALARM TRIGGERED]: It is time for '{task[0]}'!")
                        
            except Exception as e:
                print(f"❌ [SCHEDULER ERROR]: Database lock error: {e}")
                
            last_checked_minute = current_time
            
        # Idle sleep to keep processor usage at 0%
        time.sleep(10)

if __name__ == "__main__":
    persistent_clock_loop()