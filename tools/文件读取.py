import os
import re
from typing import Optional


class Tools:
    def __init__(self):
        # 容器内的工作区根目录（对应 Docker 挂载的 D:\AI\AI-Workspace）
        self.workspace_root = "/app/workspace"

    def workspace_reader(self, action: str, path: str) -> str:
        """
        列出工作区目录或读取文件内容（仅限 /app/workspace 范围内）。

        Args:
            action (str): 操作类型。'list' 列出目录，'read' 读取文件内容。
            path (str): 目标路径。支持相对路径（如 'docs/'）、容器绝对路径（如 '/app/workspace/data/test.csv'）
                        或 Windows 绝对路径（如 'D:/AI/AI-Workspace/data/test.csv'）。
        """
        # 1. 路径映射：将各种输入映射为相对于工作区根目录的路径
        base = os.path.abspath(self.workspace_root)

        # ① 如果是 Windows 绝对路径（如 D:/AI/AI-Workspace/data）
        if re.match(r"^[A-Za-z]:[/\\]", path):
            # 将反斜杠转为正斜杠，统一格式
            norm_path = path.replace("\\", "/")
            # 提取 "AI-Workspace/" 之后的相对路径
            match = re.search(r"AI-Workspace/(.*)", norm_path, re.IGNORECASE)
            if match:
                rel_path = match.group(1)
            else:
                # 如果路径中没有 AI-Workspace，则去掉盘符和冒号，保留剩余路径
                rel_path = re.sub(r"^[A-Za-z]:[/\\]", "", path).replace("\\", "/")
        # ② 如果是容器内绝对路径（以 /app/workspace 开头）
        elif path.startswith(self.workspace_root):
            rel_path = os.path.relpath(path, self.workspace_root)
        else:
            # ③ 否则当作相对路径（去除开头的 /）
            rel_path = path.lstrip("/")

        # 拼接并规范化
        full_path = os.path.normpath(os.path.join(base, rel_path))

        # 安全检查：确保最终路径仍在 workspace 根目录下
        if not full_path.startswith(base):
            return f"❌ 错误：不允许访问 '{path}'，路径超出工作区范围。"

        # 2. 检查路径是否存在
        if not os.path.exists(full_path):
            return f"❌ 错误：路径不存在 '{path}' (完整路径: {full_path})"

        # 3. 执行操作
        # ----------- 列出目录 -----------
        if action == "list":
            if not os.path.isdir(full_path):
                return f"❌ 错误：'{path}' 不是一个目录。"
            try:
                items = os.listdir(full_path)
                result = []
                for item in items:
                    item_full = os.path.join(full_path, item)
                    if os.path.isdir(item_full):
                        result.append(f"📁 {item}/")
                    else:
                        size = os.path.getsize(item_full)
                        if size < 1024:
                            size_str = f"{size} B"
                        elif size < 1024 * 1024:
                            size_str = f"{size/1024:.1f} KB"
                        else:
                            size_str = f"{size/(1024*1024):.1f} MB"
                        result.append(f"📄 {item} ({size_str})")
                return "📂 **工作区目录列表** (`{}`):\n".format(path) + "\n".join(
                    sorted(result)
                )
            except Exception as e:
                return f"❌ 列出目录失败: {str(e)}"

        # ----------- 读取文件 -----------
        elif action == "read":
            if not os.path.isfile(full_path):
                return f"❌ 错误：'{path}' 不是一个文件。"
            try:
                # 尝试 UTF-8，失败则尝试 GBK（兼容中文 Windows 文档）
                try:
                    with open(full_path, "r", encoding="utf-8") as f:
                        content = f.read()
                except UnicodeDecodeError:
                    with open(full_path, "r", encoding="gbk") as f:
                        content = f.read()

                # 截断过长内容（保护上下文窗口）
                max_len = 8000
                if len(content) > max_len:
                    content = content[:max_len] + "\n... (内容已截断至 8000 字符)"

                return f"📄 **文件内容** (`{os.path.basename(full_path)}`):\n```\n{content}\n```"
            except Exception as e:
                return f"❌ 读取文件失败: {str(e)}"

        else:
            return f"❌ 不支持的操作 '{action}'。请使用 'list' 或 'read'。"
