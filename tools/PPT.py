from pptx import Presentation
from io import BytesIO
import base64


class Tools:
    class Valves:
        pass

    def __init__(self):
        pass

    def create_ppt(self, content: str, filename: str = "output.pptx") -> str:
        """根据文本生成 PPT（每行一页标题，添加默认标题样式）"""
        try:
            prs = Presentation()
            lines = content.strip().split("\n")
            for line in lines:
                if line.strip():
                    slide_layout = prs.slide_layouts[1]  # 标题+内容
                    slide = prs.slides.add_slide(slide_layout)
                    title = slide.shapes.title
                    title.text = line.strip()
            bio = BytesIO()
            prs.save(bio)
            b64 = base64.b64encode(bio.getvalue()).decode()
            return f"PPT 已生成，共 {len(lines)} 页：{filename}"
        except Exception as e:
            return f"生成出错：{str(e)}"
