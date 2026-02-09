import sys
import os
import asyncio

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), "src"))

try:
    from logic import get_daily_almanac, search_auspicious_days
    print("Logic Import: OK")
    
    res = get_daily_almanac()
    if "yi" in res:
        print("Logic Execution: OK")
    else:
        print(f"Logic Execution: FAILED - {res}")
        
except ImportError as e:
    print(f"Logic Import: FAILED - {e}")

try:
    from server import server
    print("Server Import: OK")
except ImportError as e:
    print(f"Server Import: FAILED - {e}")
