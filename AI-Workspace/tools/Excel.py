from openpyxl import Workbook, load_workbook
from io import BytesIO
import base64


class Tools:
    class Valves:
        pass

    def __init__(self):
        pass

    def read_excel(self, file_content: bytes) -> str:
        """读取 Excel 返回 Markdown 表格"""
        try:
            wb = load_workbook(BytesIO(file_content), data_only=True)
            ws = wb.active
            rows = list(ws.iter_rows(values_only=True))
            if not rows:
                return "Excel 为空"
            header = rows[0]
            data = rows[1:]
            markdown = (
                "| " + " | ".join(str(cell) if cell else "" for cell in header) + " |\n"
            )
            markdown += "|---" * len(header) + "|\n"
            for row in data:
                markdown += (
                    "| "
                    + " | ".join(str(cell) if cell else "" for cell in row)
                    + " |\n"
                )
            return markdown
        except Exception as e:
            return f"读取 Excel 出错：{str(e)}"

    def create_excel(self, data: str, filename: str = "output.xlsx") -> str:
        """根据 CSV/表格数据生成 Excel（data 为 CSV 字符串）"""
        try:
            lines = data.strip().split("\n")
            wb = Workbook()
            ws = wb.active
            for i, line in enumerate(lines, 1):
                cells = line.split(",")
                for j, cell in enumerate(cells, 1):
                    ws.cell(row=i, column=j, value=cell.strip())
            bio = BytesIO()
            wb.save(bio)
            b64 = base64.b64encode(bio.getvalue()).decode()
            return f"Excel 已生成：{filename}（数据已编码）"
        except Exception as e:
            return f"生成出错：{str(e)}"
