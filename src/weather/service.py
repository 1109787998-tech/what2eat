import httpx
from fastapi import HTTPException

#01｜导入模块并定义业务函数
async def fetch_weather(
    client: httpx.AsyncClient,
    city: str
):
    city = city.strip()
#02｜准备外部 API 请求地址
    #调用 AsyncClient 实例的 get() 方法发送请求等待响应
    #获取城市经纬度
    try:
        geo_url = (
            #API Endpoint（接口地址）
            f"https://geocoding-api.open-meteo.com/v1/search"
            #URL Parameters（请求参数）
            f"?name={city}&language=zh&count=1"
        )
    #03｜发送 HTTP 请求
        geo_response = await client.get(geo_url)
    #04 检查 HTTP 响应状态
        #HTTPX 的 Response 实例方法，不需要传入参数
        geo_response.raise_for_status()
    #05｜提取响应中的 JSON 数据
        #读取服务器响应体中的 JSON 内容，将其解析成 Python 数据
        geo_data = geo_response.json()
    #06｜先取值再判断判断
        if "results" not in geo_data or len(geo_data["results"]) == 0:
            return None
    #07 从嵌套字典与列表中提取经纬度    
        lat = geo_data["results"][0]["latitude"]
        lon = geo_data["results"][0]["longitude"]


        # 携带经纬度构建天气 API 请求地址
        # 需要获取当天最高气温、最低气温以及当前天气状况
        weather_url = (
            f"https://api.open-meteo.com/v1/forecast"
            f"?latitude={lat}&longitude={lon}"
            f"&daily=temperature_2m_max,temperature_2m_min"
            f"&current=weather_code"
            f"&timezone=Asia/Shanghai"
            f"&forecast_days=1"
        )

        #发起请求并返回天气数据后解析
        weather_response = await client.get(weather_url)
        weather_response.raise_for_status()
        weather_data = weather_response.json()
        
        #两个天气子字典，每日和当前
        current = weather_data.get("current", {})
        daily = weather_data.get("daily", {})
        
        if not current or not daily:
            return None

        # ===== 天气代码对应表 =====
        #这个字典的作用就是建立天气代码与中文天气描述的对应关系
        weather_codes = {
            0: "晴",
            1: "大致晴朗",
            2: "部分多云",
            3: "阴",
            45: "雾",
            48: "雾凇",
            51: "毛毛雨",
            61: "小雨",
            63: "中雨",
            65: "大雨",
            71: "小雪",
            73: "中雪",
            75: "大雪",
            95: "雷阵雨",
        }
    # 02｜获取天气代码并转换为中文
        # ===== 获取天气代码 =====
        code_today = current.get("weather_code")

        # ===== 转换为中文天气描述 =====
        if code_today is None:
            description = "暂无天气描述"
        else:
            description = weather_codes.get( code_today,f"天气代码 {code_today}")

        # 03 提取最高气温和最低气温
        # ===== 提取当天最高、最低气温 =====
        min_t = daily.get("temperature_2m_min", [None])[0]
        max_t = daily.get("temperature_2m_max", [None])[0]

        #04｜组装并返回业务数据
        ## ===== 整理天气响应数据 =====
        return {
            "城市": city,
            "最低气温": f"{min_t}°C" if min_t is not None else "N/A",
            "最高气温": f"{max_t}°C" if max_t is not None else "N/A",
            "天气": description,
        }

      # ===== 09 处理 HTTP 请求异常 =====
    except httpx.HTTPError as exc:
        raise HTTPException(
            status_code=502,
            detail="天气服务请求失败"
        ) from exc