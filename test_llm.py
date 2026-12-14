import asyncio
import os
import httpx


async def main():

    # ===== 01 准备 API 地址与请求头 =====
    url = "https://api.deepseek.com/chat/completions"

    headers = {
        "Authorization": f"Bearer {os.environ['DEEPSEEK_API_KEY']}"
    }

    # ===== 02 准备请求体 =====
    payload = {
        "model": "deepseek-flash",
        "messages": [
            {
                "role": "user",
                "content": "今天成都下雨，推荐一道适合吃的菜"
            }
        ],
        "stream": False,
        "thinking": {"type": "disabled"}
    }

    # ===== 03 创建客户端并发送请求 =====
    async with httpx.AsyncClient(timeout=120) as client:

        response = await client.post(
            url,
            headers=headers,
            json=payload
        )

        response.raise_for_status()

        # ===== 04 解析响应并提取内容 =====
        data = response.json()

        content = data["choices"][0]["message"]["content"]

        print(content)


asyncio.run(main())