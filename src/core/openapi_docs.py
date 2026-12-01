"""只增强 OpenAPI 接口文档，不修改真实 HTTP 响应或业务逻辑。"""

from fastapi import FastAPI

# 键为请求方法和完整接口路径，值为接口的中文说明。
API_DESCRIPTIONS = {
    ("post", "/auth/jwt/login"): "使用邮箱和密码登录。成功后生成随机访问令牌，保存到 Redis，有效期为 3600 秒。客户端通过 Authorization: Bearer 携带令牌。此路径沿用原项目命名，实际令牌采用 Redis 存储策略。",
    ("post", "/auth/jwt/logout"): "携带当前 Bearer 令牌退出登录，删除 Redis 中对应的令牌记录；其他登录令牌不受影响。",
    ("post", "/auth/cookie/login"): "使用邮箱和密码登录。成功后将访问令牌保存到 PostgreSQL，并通过 Set-Cookie 向浏览器设置认证 Cookie，有效期为 3600 秒。",
    ("post", "/auth/cookie/logout"): "携带当前认证 Cookie 退出登录，删除 PostgreSQL 中对应的令牌记录，并通知浏览器清除认证 Cookie。",
    ("post", "/auth/register"): "提交邮箱、密码及可选昵称注册账号。系统校验数据、对密码进行哈希处理并保存用户，成功后返回公开用户信息。新账号默认启用、非超级用户、未验证。",
    ("post", "/auth/forgot-password"): "提交邮箱申请重置密码。符合条件的账号将生成重置令牌并触发回调。为保护账号隐私，邮箱不存在等情况也返回 202；当前工程只记录日志，尚未接入邮件发送。",
    ("post", "/auth/reset-password"): "提交密码重置令牌和新密码，系统检查令牌有效性并更新密码哈希。",
    ("post", "/auth/request-verify-token"): "提交邮箱申请账号验证。符合条件的账号将生成验证令牌并触发回调；当前工程只记录日志，尚未接入邮件发送。",
    ("post", "/auth/verify"): "提交账号验证令牌。验证成功后将用户标记为已验证，并返回公开用户信息。",
    ("get", "/users/me"): "使用有效的 Bearer 令牌或认证 Cookie 获取当前登录且已启用的用户信息，不返回密码。",
    ("patch", "/users/me"): "修改当前登录用户的信息，例如昵称、邮箱或密码。只提交需要修改的字段；普通用户不能通过此接口修改自己的启用状态、超级用户权限或验证状态。",
    ("get", "/users/{id}"): "超级用户按用户 UUID 查询指定用户的公开信息，需要有效登录凭证和超级用户权限。",
    ("patch", "/users/{id}"): "超级用户按用户 UUID 修改指定用户的信息及账号状态，只提交需要修改的字段。",
    ("delete", "/users/{id}"): "超级用户按用户 UUID 删除指定用户，成功后返回 204，无响应正文。",
    ("post", "/dishes/"): "提交菜品名称和可选描述，校验后将菜品保存到 PostgreSQL，成功返回 201 及新建菜品信息。当前接口未设置登录限制。",
}

HEADER_GUIDE = (
    "\n\n**响应头中文说明**：`Content-Type` 表示响应正文的数据格式，"
    "例如 `application/json`；`Content-Length` 表示响应正文的字节数；"
    "`Date` 表示服务器生成响应的时间；`Server` 表示服务器软件标识。"
    "具体响应头以实际返回为准。Cookie 接口另有 `Set-Cookie` 说明。"
)


def register_openapi_docs(app: FastAPI) -> None:
    """在框架生成的接口文档上补充中文说明，保留原始路由及响应模型。"""
    # 保存 FastAPI 实例原有的 openapi() 方法，继续由框架生成完整文档。
    original_openapi = app.openapi

    def custom_openapi() -> dict:
        # OpenAPI 是描述接口的 JSON 文档；框架负责生成及缓存。
        schema = original_openapi()
        info = schema["info"]
        if HEADER_GUIDE not in info.get("description", ""):
            info["description"] = info.get("description", "") + HEADER_GUIDE

        # 只增强已存在的接口，不创建新接口、不修改状态码。
        for (method, path), description in API_DESCRIPTIONS.items():
            operation = schema.get("paths", {}).get(path, {}).get(method)
            if operation is None:
                continue
            operation["description"] = description

            for status_code, response in operation.get("responses", {}).items():
                if "$ref" in response:
                    continue
                headers = response.setdefault("headers", {})
                headers.setdefault("Date", {
                    "description": "服务器生成响应的时间（如服务器提供）。",
                    "schema": {"type": "string"},
                })
                headers.setdefault("Server", {
                    "description": "服务器软件标识（如服务器提供）。",
                    "schema": {"type": "string"},
                })
                if status_code != "204" and response.get("content"):
                    headers.setdefault("Content-Length", {
                        "description": "响应正文的字节数（如响应包含此头）。",
                        "schema": {"type": "integer", "minimum": 0},
                    })
                if status_code == "204" and path in (
                    "/auth/cookie/login", "/auth/cookie/logout"
                ):
                    cookie_description = (
                        "设置 fastapiusersauth 认证 Cookie，供后续请求携带。"
                        if path.endswith("/login")
                        else "清除 fastapiusersauth 认证 Cookie，使浏览器停止携带该令牌。"
                    )
                    headers.setdefault("Set-Cookie", {
                        "description": cookie_description,
                        "schema": {"type": "string"},
                    })
        return schema

    # 用增强后的文档生成函数替换应用实例原来的文档入口。
    app.openapi = custom_openapi
