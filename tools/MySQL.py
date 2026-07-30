import pymysql


class Tools:
    class Valves:
        pass

    def __init__(self):
        pass

    def execute_mysql(self, query: str) -> str:
        """
        执行 MySQL 查询并返回纯文本结果（仅支持 SELECT）。
        """
        try:
            query_lower = query.strip().lower()
            if not query_lower.startswith("select"):
                return "安全限制：只允许执行 SELECT 查询。"

            conn = pymysql.connect(
                host="host.docker.internal",
                port=3307,
                user="root",
                password="123456",
                database="lab",
                charset="utf8mb4",
            )

            cursor = conn.cursor()
            cursor.execute(query)

            # 获取列名
            columns = [desc[0] for desc in cursor.description]
            rows = cursor.fetchall()
            conn.close()

            if not rows:
                return "查询结果为空。"

            # 构建纯文本表格
            result = " | ".join(columns) + "\n"
            result += "-" * len(result) + "\n"
            for row in rows:
                row_str = " | ".join(str(item) for item in row)
                result += row_str + "\n"

            return f"查询成功，共 {len(rows)} 条记录：\n\n{result}"

        except pymysql.err.OperationalError as e:
            return f"数据库连接失败：{str(e)}"
        except pymysql.err.ProgrammingError as e:
            return f"SQL 语法错误：{str(e)}"
        except Exception as e:
            return f"执行查询出错：{str(e)}"
