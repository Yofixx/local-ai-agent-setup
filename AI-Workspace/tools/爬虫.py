import requests
from bs4 import BeautifulSoup


class Tools:
    class Valves:
        pass

    def __init__(self):
        pass

    def fetch_webpage(self, url: str) -> str:
        """
        抓取指定网页的标题和正文内容（纯文本），自动截断至 8000 字符。
        """
        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            }
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            response.encoding = response.apparent_encoding

            soup = BeautifulSoup(response.text, "html.parser")

            title = soup.title.string.strip() if soup.title else "无标题"

            # 移除无关标签
            for tag in soup(["script", "style", "noscript", "header", "footer", "nav"]):
                tag.decompose()

            # 提取纯文本
            text = soup.get_text(separator="\n")
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = "\n".join(chunk for chunk in chunks if chunk)

            # ===== 核心优化：截断至 8000 字符 =====
            MAX_LENGTH = 8000
            if len(text) > MAX_LENGTH:
                text = text[:MAX_LENGTH] + "\n\n...（内容过长，已截断至 8000 字符）"

            return f"标题：{title}\n\n正文：\n{text}"

        except requests.exceptions.Timeout:
            return "请求超时，请稍后再试。"
        except requests.exceptions.ConnectionError:
            return "网络连接失败，请检查网络或URL是否正确。"
        except requests.exceptions.HTTPError as e:
            return f"HTTP错误：{e.response.status_code} - {e.response.reason}"
        except Exception as e:
            return f"抓取网页时出错：{str(e)}"
