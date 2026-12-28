"""
新闻文本处理工具

清理来自外部 API 的标题和链接，规则与 main.py 中的 clean_title / normalize_url 一致。
"""

import re

# txt 文件中失败 ID 区块的标题行
FAILED_IDS_HEADER = "==== 以下ID请求失败 ===="

MAX_TITLE_LENGTH = 500


def clean_title(title) -> str:
    """合并空白、限制长度，并去除 txt 存储格式的字段标记"""
    title = re.sub(r'\s+', ' ', str(title))[:MAX_TITLE_LENGTH]
    return re.sub(r'\[(URL|MOBILE):', r'［\1:', title).strip()


def normalize_url(url) -> str:
    """只接受 http(s) 链接，并对会影响消息格式的字符做百分号编码；无效时返回空字符串"""
    if not isinstance(url, str):
        return ""
    url = url.strip()
    if not re.match(r'https?://[^/]', url, re.IGNORECASE) or re.search(
        r'[\s\x00-\x1f\x7f]', url
    ):
        return ""
    return re.sub(r'[<>"\'|()\[\]\\`]', lambda m: f"%{ord(m.group()):02X}", url)
