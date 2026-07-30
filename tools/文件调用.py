import os
import re
from typing import Optional

# PDF 解析
try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None

# Word 解析
try:
    from docx import Document
except ImportError:
    Document = None

# PPT 解析
try:
    from pptx import Presentation
except ImportError:
    Presentation = None


class Tools:
    def __init__(self):
        # 容器内工作区根目录（对应挂载的 D:\AI\AI-Workspace）
        self.workspace_root = "/app/workspace"
        # 知识库目录（也可以读取）
        self.knowledge_root = "/app/knowledge"

    def doc_reader(self, file_path: str, max_chars: int = 8000) -> str:
        """
        读取 PDF、Word、PPT 文件内容，返回纯文本（支持工作区和知识库路径）。

        Args:
            file_path (str): 文件路径，支持：
                - 相对路径（如 'docs/简历.pdf'）
                - 容器绝对路径（如 '/app/workspace/docs/简历.pdf'）
                - Windows 绝对路径（如 'D:/AI/AI-Workspace/docs/简历.pdf'）
            max_chars (int): 最大返回字符数，默认 8000
        """
        # 1. 路径映射（统一为容器内绝对路径）
        full_path = self._resolve_path(file_path)
        if not full_path:
            return f"❌ 无法解析路径：{file_path}"

        if not os.path.exists(full_path):
            return f"❌ 文件不存在：{file_path}"

        # 2. 根据扩展名选择解析器
        ext = os.path.splitext(full_path)[1].lower()
        content = ""

        try:
            if ext == ".pdf":
                if PdfReader is None:
                    return "❌ pypdf 库未安装，请安装 pypdf"
                content = self._read_pdf(full_path)
            elif ext in [".docx", ".doc"]:
                if Document is None:
                    return "❌ python-docx 库未安装，请安装 python-docx"
                content = self._read_docx(full_path)
            elif ext in [".pptx", ".ppt"]:
                if Presentation is None:
                    return "❌ python-pptx 库未安装，请安装 python-pptx"
                content = self._read_pptx(full_path)
            else:
                # 纯文本文件直接读取
                with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()
        except Exception as e:
            return f"❌ 读取文件失败：{str(e)}"

        # 截断
        if len(content) > max_chars:
            content = content[:max_chars] + "\n... (内容已截断)"
        return (
            f"📄 **文件内容** (`{os.path.basename(full_path)}`):\n```\n{content}\n```"
        )

    # ---------- 内部方法 ----------
    def _resolve_path(self, path: str) -> str:
        """将各种路径格式统一映射为容器内绝对路径"""
        base = os.path.abspath(self.workspace_root)

        # 如果已经是容器绝对路径且以 /app/workspace 开头
        if path.startswith("/app/workspace") or path.startswith("/app/knowledge"):
            return os.path.normpath(path)

        # 如果是 Windows 绝对路径（D:/...），尝试提取相对部分
        if re.match(r"^[A-Za-z]:[/\\]", path):
            # 尝试匹配 AI-Workspace 或 Knowledge 后的部分
            for root_dir in ["AI-Workspace", "Knowledge"]:
                match = re.search(rf"{root_dir}[/\\](.*)", path, re.IGNORECASE)
                if match:
                    rel = match.group(1)
                    if root_dir == "AI-Workspace":
                        return os.path.join(self.workspace_root, rel)
                    else:
                        return os.path.join(self.knowledge_root, rel)
            # 如果匹配不到，去掉盘符作为相对路径
            rel = re.sub(r"^[A-Za-z]:[/\\]", "", path).replace("\\", "/")
            return os.path.join(base, rel)

        # 相对路径
        return os.path.normpath(os.path.join(base, path))

    def _read_pdf(self, path: str) -> str:
        reader = PdfReader(path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text

    def _read_docx(self, path: str) -> str:
        doc = Document(path)
        return "\n".join([para.text for para in doc.paragraphs])

    def _read_pptx(self, path: str) -> str:
        prs = Presentation(path)
        text = ""
        for slide in prs.slides:
            for shape in slide.shapes:
                if hasattr(shape, "text"):
                    text += shape.text + "\n"
        return text
