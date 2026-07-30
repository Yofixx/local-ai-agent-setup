import os
import re
from datetime import datetime


class Tools:
    class Valves:
        pass

    def __init__(self):
        pass

    def save_content(self, content: str, filename: str = "", folder: str = "") -> str:
        """
        将内容保存到本地知识库。
        folder 可以是：
        - 简写：folder = "案例"  → 保存到 /app/knowledge/案例/
        - 完整路径：folder = "D:/AI/Knowledge/案例" → 自动提取相对路径
        """
        try:
            if not folder or folder.strip() == "":
                folder = "草稿"

            folder = folder.strip()
            folder = folder.replace("\\", "/")

            # 如果用户输入了完整 Windows 路径，提取相对部分
            if folder.startswith("D:/AI/Knowledge") or folder.startswith(
                "D:/AI/Knowleage"
            ):
                # 去掉基础路径部分，只保留后面的相对路径
                folder = (
                    folder.replace("D:/AI/Knowledge", "")
                    .replace("D:/AI/Knowleage", "")
                    .lstrip("/")
                )
                if folder == "":
                    folder = "."  # 表示根目录

            # 容器内根目录（挂载点）
            base_dir = "/app/knowledge"
            target_dir = os.path.join(base_dir, folder)
            os.makedirs(target_dir, exist_ok=True)

            # 处理文件名
            if not filename or filename.strip() == "":
                lines = content.strip().split("\n")
                if lines and lines[0].startswith("# "):
                    filename = lines[0].replace("# ", "").strip()
                else:
                    filename = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = filename[:50]

            filename = re.sub(r'[<>:"/\\|?*]', "_", filename).strip()
            if "." not in filename:
                filename += ".txt"

            filepath = os.path.join(target_dir, filename)

            # 防止覆盖
            if os.path.exists(filepath):
                base, ext = os.path.splitext(filename)
                counter = 1
                while os.path.exists(
                    os.path.join(target_dir, f"{base}_{counter}{ext}")
                ):
                    counter += 1
                filepath = os.path.join(target_dir, f"{base}_{counter}{ext}")

            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)

            # 返回相对路径（方便用户查看）
            rel_path = os.path.relpath(filepath, base_dir)
            return f"✅ 已保存到：{rel_path}"

        except Exception as e:
            return f"❌ 保存失败：{str(e)}"
