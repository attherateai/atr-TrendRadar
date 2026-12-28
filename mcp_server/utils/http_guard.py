"""
HTTP 访问控制

- 配置了 MCP_AUTH_TOKEN 时：每个请求必须携带 Authorization: Bearer <token>
- 未配置时：只接受发往本机地址的请求（检查 Host 和 Origin）
"""

import hmac
import ipaddress
import json
from urllib.parse import urlsplit


def is_loopback_host(host: str) -> bool:
    """判断主机名是否为本机回环地址"""
    if host.lower() == "localhost":
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


def _is_local_netloc(value: str) -> bool:
    """判断 Host 头（或 Origin 的主机部分）是否指向本机"""
    try:
        return is_loopback_host(urlsplit(f"//{value}").hostname or "")
    except ValueError:
        return False


class HttpGuard:
    """ASGI 中间件：校验访问令牌，或在没有令牌时限制为本机访问"""

    def __init__(self, app, token: str = ""):
        self.app = app
        self.token = token.encode("utf-8")

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        headers = dict(scope["headers"])
        if self.token:
            if not self._has_valid_token(headers):
                await self._reject(send, 401, "Unauthorized")
                return
        elif not self._is_local_request(headers):
            await self._reject(send, 403, "Forbidden: set MCP_AUTH_TOKEN for non-local access")
            return

        await self.app(scope, receive, send)

    def _has_valid_token(self, headers: dict) -> bool:
        scheme, _, value = headers.get(b"authorization", b"").partition(b" ")
        return scheme.lower() == b"bearer" and hmac.compare_digest(value.strip(), self.token)

    @staticmethod
    def _is_local_request(headers: dict) -> bool:
        if not _is_local_netloc(headers.get(b"host", b"").decode("latin-1")):
            return False
        scheme, _, netloc = headers.get(b"origin", b"").decode("latin-1").partition("://")
        # 桌面客户端可能不发送 Origin，或使用非 http(s) 的 Origin
        return scheme.lower() not in ("http", "https") or _is_local_netloc(netloc)

    @staticmethod
    async def _reject(send, status: int, message: str) -> None:
        response_headers = [(b"content-type", b"application/json")]
        if status == 401:
            response_headers.append((b"www-authenticate", b"Bearer"))
        await send({"type": "http.response.start", "status": status, "headers": response_headers})
        await send({"type": "http.response.body", "body": json.dumps({"error": message}).encode("utf-8")})
