import os
import shutil
import re
from typing import Literal


class Tools:
    def __init__(self):
        self.workspace_root = "/app/workspace"
        self.knowledge_root = "/app/knowledge"
        self.allowed_roots = [self.workspace_root, self.knowledge_root]

    def file_manager(
        self, action: Literal["rename", "move", "copy"], source: str, target: str
    ) -> str:
        """
        管理工作区或知识库中的文件：重命名、移动、复制。
        操作仅限于 /app/workspace 和 /app/knowledge 范围内。

        Args:
            action (str): 操作类型，'rename'、'move' 或 'copy'
            source (str): 源文件路径（支持相对路径、容器绝对路径、Windows 绝对路径）
            target (str): 目标路径（对于 rename，是新的文件名；对于 move/copy，是目标文件或目录的完整路径）
        """
        # 1. 解析源路径（必须存在）
        src_full = self._resolve_path(source, must_exist=True)
        if not src_full:
            return f"❌ 无法解析源路径：{source}"
        if not os.path.exists(src_full):
            return f"❌ 源文件不存在：{source}"
        if not os.path.isfile(src_full):
            return f"❌ 源路径不是一个文件：{source}"

        # 2. 解析目标路径（可以不存在）
        tgt_full = self._resolve_path(target, must_exist=False)
        if not tgt_full:
            return f"❌ 无法解析目标路径：{target}"

        # 3. 安全检查
        if not self._is_inside_allowed(src_full):
            return f"❌ 源路径不在允许的工作区或知识库范围内：{source}"
        if not self._is_inside_allowed(tgt_full):
            return f"❌ 目标路径不在允许的工作区或知识库范围内：{target}"

        # 4. 执行操作
        try:
            if action == "rename":
                # 重命名必须在同一目录
                if os.path.dirname(src_full) != os.path.dirname(tgt_full):
                    return "❌ 重命名操作目标路径必须在同一目录下，请使用 move 操作来移动文件"
                if os.path.exists(tgt_full):
                    return f"❌ 目标文件已存在：{target}"
                shutil.move(src_full, tgt_full)
                return f"✅ 文件已重命名：{os.path.basename(src_full)} → {os.path.basename(tgt_full)}"

            elif action == "move":
                # 如果目标是一个已存在的目录，则将源文件移入该目录
                if os.path.isdir(tgt_full):
                    dest_path = os.path.join(tgt_full, os.path.basename(src_full))
                else:
                    dest_path = tgt_full
                if os.path.exists(dest_path):
                    return f"❌ 目标已存在：{dest_path}"
                shutil.move(src_full, dest_path)
                return f"✅ 文件已移动：{os.path.basename(src_full)} → {dest_path}"

            elif action == "copy":
                if os.path.isdir(tgt_full):
                    dest_path = os.path.join(tgt_full, os.path.basename(src_full))
                else:
                    dest_path = tgt_full
                if os.path.exists(dest_path):
                    return f"❌ 目标已存在：{dest_path}"
                shutil.copy2(src_full, dest_path)
                return f"✅ 文件已复制：{os.path.basename(src_full)} → {dest_path}"

            else:
                return f"❌ 不支持的操作：{action}，请使用 rename、move 或 copy"

        except Exception as e:
            return f"❌ 操作失败：{str(e)}"

    # ---------- 辅助方法 ----------
    def _resolve_path(self, path: str, must_exist: bool = False) -> str:
        """
        将用户输入的路径解析为容器内绝对路径。
        支持相对路径、容器绝对路径、Windows 绝对路径。
        """
        # 统一正斜杠
        path = path.replace("\\", "/")

        # 1. 如果已经是容器绝对路径且以允许的根目录开头
        for root in self.allowed_roots:
            if path.startswith(root):
                normalized = os.path.normpath(path)
                if must_exist and not os.path.exists(normalized):
                    return None
                return normalized

        # 2. 如果是 Windows 绝对路径（如 D:/AI/AI-Workspace/...）
        if re.match(r"^[A-Za-z]:/", path):
            # 查找 AI-Workspace 或 Knowledge
            for root_dir in ["AI-Workspace", "Knowledge"]:
                pattern = rf"{root_dir}/(.*)"
                match = re.search(pattern, path, re.IGNORECASE)
                if match:
                    rel = match.group(1)
                    if root_dir == "AI-Workspace":
                        normalized = os.path.normpath(
                            os.path.join(self.workspace_root, rel)
                        )
                    else:
                        normalized = os.path.normpath(
                            os.path.join(self.knowledge_root, rel)
                        )
                    if must_exist and not os.path.exists(normalized):
                        return None
                    return normalized
            # 如果匹配不到任何已知根目录，返回 None
            return None

        # 3. 相对路径
        # 如果以 knowledge/ 或 Knowledge/ 开头，则映射到知识库
        if path.lower().startswith("knowledge/"):
            rel = path[len("knowledge/") :]
            normalized = os.path.normpath(os.path.join(self.knowledge_root, rel))
            if must_exist and not os.path.exists(normalized):
                return None
            return normalized
        else:
            # 默认映射到工作区
            normalized = os.path.normpath(os.path.join(self.workspace_root, path))
            if must_exist and not os.path.exists(normalized):
                return None
            return normalized

    def _is_inside_allowed(self, path: str) -> bool:
        """检查路径是否在允许的根目录内"""
        path = os.path.abspath(path)
        for root in self.allowed_roots:
            if path.startswith(os.path.abspath(root)):
                return True
        return False
