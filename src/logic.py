import sys
from datetime import datetime, timedelta

# Try to import lunar_python
try:
    from lunar_python import Solar, Lunar
    LUNAR_AVAILABLE = True
except ImportError:
    LUNAR_AVAILABLE = False

def get_daily_almanac(date_str: str = None) -> dict:
    """
    Get the lunar almanac (Huangli) for a specific date.
    
    Args:
        date_str (str, optional): Date in 'YYYY-MM-DD' format. Defaults to today.
    
    Returns:
        dict: Almanac data including Lunar date, Yi (Good for), Ji (Bad for), etc.
    """
    if not LUNAR_AVAILABLE:
        return {"error": "Library 'lunar_python' not installed. Please check requirements."}
    
    try:
        if not date_str:
            dt = datetime.now()
        else:
            # Handle YYYY-MM-DD
            dt = datetime.strptime(date_str, "%Y-%m-%d")
            
        solar = Solar.fromYmd(dt.year, dt.month, dt.day)
        lunar = solar.getLunar()
        
        # Helper to safely get list or string
        yi = lunar.getDayYi() # Returns list of strings usually
        ji = lunar.getDayJi()
        
        return {
            "date": dt.strftime("%Y-%m-%d"),
            "lunar_date_text": f"{lunar.getYearInChinese()}年{lunar.getMonthInChinese()}月{lunar.getDayInChinese()}",
            "lunar_year": lunar.getYearInGanZhi(),
            "lunar_month": lunar.getMonthInGanZhi(),
            "lunar_day": lunar.getDayInGanZhi(),
            "solar_term": lunar.getJieQi(), # 節氣 (Returns string or empty)
            "zodiac": lunar.getYearShengXiao(), # 生肖
            "constellation": solar.getXingZuo(), # 星座
            "yi": yi, # 宜
            "ji": ji, # 忌
            "chong": f"沖{lunar.getDayChongDesc()}", # 沖 (e.g. 沖猴)
            "sha": f"煞{lunar.getDaySha()}", # 煞 (e.g. 煞北)
            "gods": {
                "xi": lunar.getDayPositionXi(), # 喜神
                "cai": lunar.getDayPositionCai(), # 財神
                "fu": lunar.getDayPositionFu()  # 福神
            }
        }
    except Exception as e:
        return {"error": str(e)}

def search_auspicious_days(activity: str, start_date_str: str = None, days: int = 30) -> list:
    """
    Search for auspicious days (Yi) for a specific activity within a range.
    
    Args:
        activity (str): Activity to check (e.g., "嫁娶", "開市", "動土").
        start_date_str (str, optional): Start date YYYY-MM-DD. Defaults to today.
        days (int, optional): Number of days to search. Defaults to 30.
    
    Returns:
        list: List of dicts with date and almanac info.
    """
    if not LUNAR_AVAILABLE:
        return [{"error": "Library 'lunar_python' not installed."}]

    results = []
    try:
        if not start_date_str:
            start_dt = datetime.now()
        else:
            start_dt = datetime.strptime(start_date_str, "%Y-%m-%d")
        
        for i in range(days):
            current_dt = start_dt + timedelta(days=i)
            solar = Solar.fromYmd(current_dt.year, current_dt.month, current_dt.day)
            lunar = solar.getLunar()
            
            yi_list = lunar.getDayYi()
            
            # Simple substring check or exact match
            # The library usually returns specific terms. 
            # We'll check if any term in yi_list contains the query or vice versa.
            found = False
            for term in yi_list:
                if activity in term or term in activity:
                    found = True
                    break
            
            if found:
                results.append({
                    "date": current_dt.strftime("%Y-%m-%d"),
                    "lunar": f"{lunar.getMonthInChinese()}月{lunar.getDayInChinese()}",
                    "yi": yi_list,
                    "ji": lunar.getDayJi()
                })
                
    except Exception as e:
        return [{"error": str(e)}]
        
    return results
