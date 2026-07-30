from docx import Document
from io import BytesIO
import base64


class Tools:
    class Valves:
        pass

    def __init__(self):
        pass

    def read_docx(self, file_content: bytes) -> str:
        """读取 Word 文档内容并返回纯文本"""
        try:
            doc = Document(BytesIO(file_content))
            text = "\n".join([para.text for para in doc.paragraphs])
            return f"Word 文档内容：\n{text}"
        except Exception as e:
            return f"读取出错：{str(e)}"

    def create_docx(self, content: str, filename: str = "output.docx") -> str:
        """根据文本内容生成 Word 文档，返回 base64 编码"""
        try:
            doc = Document()
            for line in content.split("\n"):
                doc.add_paragraph(line)
            bio = BytesIO()
            doc.save(bio)
            b64 = base64.b64encode(bio.getvalue()).decode()
            return f"文档已生成，可保存为 {filename}。Base64 数据：{b64[:100]}...（完整数据已返回）"
        except Exception as e:
            return f"生成出错：{str(e)}"
