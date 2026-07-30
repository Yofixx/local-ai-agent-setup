import requests
import json


class Tools:
    class Valves:
        pass

    def __init__(self):
        pass

    def search_intl(self, query: str) -> str:
        """
        使用国际搜索引擎（Google/Bing/DuckDuckGo）检索信息。
        """
        try:
            searxng_url = "http://host.docker.internal:8082"
            params = {
                "q": query,
                "format": "json",
                "categories": "general",
                "language": "en",
            }
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }

            # ===== 核心优化：添加 15 秒超时控制（国际版网络波动大，给更多时间） =====
            response = requests.get(
                f"{searxng_url}/search",
                params=params,
                headers=headers,
                timeout=15,  # 15 秒超时
            )

            if response.status_code != 200:
                return f"搜索请求失败，状态码：{response.status_code}"

            data = response.json()
            results = data.get("results", [])[:5]

            if not results:
                return "未找到相关结果。"

            output = f"【国际搜索】关于“{query}”的搜索结果：\n\n"
            for idx, item in enumerate(results, 1):
                title = item.get("title", "No title")
                url = item.get("url", "#")
                snippet = item.get("content", item.get("snippet", ""))
                output += f"{idx}. {title}\n   {snippet}\n   Source: {url}\n\n"

            return output

        except requests.exceptions.Timeout:
            return "搜索请求超时（15秒），请检查代理是否开启，稍后再试。"
        except requests.exceptions.ConnectionError:
            return "网络连接失败，请检查代理或网络设置。"
        except Exception as e:
            return f"搜索出错：{str(e)}"
