import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.collections.model import Collection
from src.dish.models import Dish

import httpx
from src.core.config import Settings

import json
from src.recommendation.schemas import DishRecommendation, RecommendResponse
from src.weather.service import fetch_weather
# 创建配置实例，读取 .env 中的大模型配置
settings = Settings()
# ===查询当前用户收藏的全部菜品===
async def get_user_favorites(
    session: AsyncSession,
    user_id: uuid.UUID
) -> list[Dish]:

    # 查询属于当前用户的全部收藏夹
    query = select(Collection).where(
        Collection.user_id == user_id
    )

    # 执行查询，获取收藏夹实例列表
    result = await session.scalars(query)
    collections = result.all()


    # 创建字典，键为菜品 ID，值为 Dish 实例
    dishes_map: dict[int, Dish] = {}

    # 遍历所有收藏夹及其内部菜品
    for collection in collections:
        for dish in collection.dishes:
            dishes_map[dish.id] = dish

    # 提取字典中的全部菜品实例并转换为列表
    return list(dishes_map.values())


# 构建提示词
def build_prompt(
dishes: list[Dish],
weather_info: dict
) -> str:

        # 将所有菜品的名称和描述拼接成字符串
        dish_list = "\n".join(
            f"{i + 1}. {dish.name} - {dish.description or '暂无描述'}"
            #Python 内置函数，用于遍历数据时同时获取序号和对应元素。
            for i, dish in enumerate(dishes)
        )
        #02｜拼接天气信息
        weather_block = (
        f"城市：{weather_info['城市']}\n"
        f"天气：{weather_info['天气']}\n"
        f"气温：{weather_info['最低气温']} ~ {weather_info['最高气温']}"
    )
        #03｜组合完整的提示词
        return f"""你是一个专业的美食推荐助手。
            请根据以下信息，从用户的收藏菜品中推荐今天最适合吃的菜。

            ## 今日天气
            {weather_block}

            ## 用户收藏的菜品
            {dish_list}

            ## 推荐要求
            1. 从收藏列表中选择2-3道适合今天天气的菜品，
            如果不足2道，则根据实际收藏数量推荐。
            2. 根据气温和天气状况给出推荐理由。
            3. 推荐理由控制在一句话以内。

            请严格按照以下JSON格式返回，不要包含其他内容：
            {{
                "recommendations": [
                    {{"name": "菜品名", "reason": "推荐理由"}}
                ]
            }}"""

# 发送ai调用大模型
async def call_deepseek(
    prompt: str,
    model: str | None = None
) -> str:

    # 客户未指定模型时，使用配置中的默认模型
    model_name = model or settings.deepseek_model

    # 拼接完整的 API 接口地址
    url = f"{settings.deepseek_base_url}/chat/completions"

    # 检查是否配置了 API 密钥
    if not settings.deepseek_api_key:
        raise ValueError("未配置 DeepSeek API Key")

    #03｜构建请求头和请求体
        # 请求头：携带身份认证凭证
    headers = {
        "Authorization": f"Bearer {settings.deepseek_api_key}"
    }

    # 请求体：模型参数及提示词
    payload = {
        "model": model_name,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "stream": False,
        "thinking": {"type": "disabled"},
        "response_format": {"type": "json_object"}
    }
    #04｜发送请求并返回模型生成的内容
        # 创建异步 HTTP 客户端，超时设置为120秒
    async with httpx.AsyncClient(timeout=120) as client:

        # 发送 POST 请求，等待服务器响应
        response = await client.post(
            url,
            headers=headers,
            #payload 字典中保存了提示词和模型参数将这个字典序列化为 JSON 格式，
            # 负责让 HTTPX 将这个字典序列化请求体发送给服务器
            json=payload
        )

        # 检查 HTTP 请求是否成功
        response.raise_for_status()

    # 将 HTTP 响应中的 JSON 解析成 Python 字典
    data = response.json()

    # 提取大模型生成的文本
    content = data["choices"][0]["message"]["content"]

    if not content:
        raise ValueError("大模型未返回推荐内容")

    return content

# 解析返回数据与检验输出
def parse_recommendations(
    raw_text: str
) -> list[DishRecommendation]:
    # 将大模型返回的 JSON 字符串转换成 Python 数据
    data = json.loads(raw_text)
    # Python 内置函数，用于判断一个对象是否属于指定类型
    #  判断 data 是否为字典
    if not isinstance(data, dict) or not isinstance(
        data.get("recommendations"), list
    ):
        raise ValueError("大模型返回的推荐数据格式错误")

    # 获取推荐菜品列表
    items = data["recommendations"]

    #校验并创建菜品推荐实例
       # 遍历推荐菜品列表，校验每个字典并创建模型实例
    return [
        DishRecommendation.model_validate(item)
        for item in items
    ]

# 串联全部业务
async def get_recommendation(
    session: AsyncSession,
    user_id: uuid.UUID,
    city: str,
    http_client: httpx.AsyncClient,
    model: str | None = None
) -> RecommendResponse:

    # ===== 01 获取用户收藏菜品 =====
    dishes = await get_user_favorites(session, user_id)

    if not dishes:
        raise ValueError("用户没有收藏任何菜品，请先添加收藏")

    # ===== 02 获取城市天气 =====
    weather_info = await fetch_weather(http_client, city)

    if weather_info is None:
        raise ValueError(f"无法获取{city}的天气信息")

    # ===== 03 构造提示词 =====
    prompt = build_prompt(dishes, weather_info)

    # ===== 04 确定模型并调用大模型 =====
    model_name = model or settings.deepseek_model

    if model_name != settings.deepseek_model:
        raise ValueError("不支持指定的模型")

    raw_result = await call_deepseek(prompt, model_name)

    # ===== 05 解析模型返回结果 =====
    try:
        recommendations = parse_recommendations(raw_result)
    except ValueError as exc:
        raise RuntimeError("大模型返回的数据格式错误") from exc

    # ===== 06 校验推荐数量 =====
    if not min(2, len(dishes)) <= len(recommendations) <= min(3, len(dishes)):
        raise RuntimeError("大模型返回的推荐数量不符合要求")

    # ===== 07 校验菜品归属及重复推荐 =====
    favorite_names = {dish.name for dish in dishes}

    for recommendation in recommendations:
        if recommendation.name not in favorite_names:
            raise RuntimeError("大模型推荐了未收藏或重复的菜品")

        favorite_names.remove(recommendation.name)

    # ===== 08 组装最终响应实例 =====
    temperature = (
        f"{weather_info['最低气温']} ~ "
        f"{weather_info['最高气温']}"
    )

    return RecommendResponse(
        city=weather_info["城市"],
        weather=weather_info["天气"],
        temperature=temperature,
        recommendations=recommendations,
        model_used=model_name
    )