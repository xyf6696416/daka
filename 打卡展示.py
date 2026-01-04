from flask import Flask, render_template_string
import csv
import os

# 初始化Flask应用
app = Flask(__name__)

# CSV文件路径（请确保此处是你的实际CSV文件名，可自行修改）
CSV_FILE_PATH = "daka_records.csv"

def read_daka_csv():
    """
    读取CSV打卡文件内容，返回表头和数据列表
    """
    # 初始化表头和数据
    header = []
    daka_data = []

    # 检查CSV文件是否存在
    if not os.path.exists(CSV_FILE_PATH):
        return header, f"错误：未找到CSV文件，请确认文件路径为 {CSV_FILE_PATH}"

    try:
        # 以utf-8编码读取CSV文件
        with open(CSV_FILE_PATH, 'r', encoding='utf-8') as csv_file:
            csv_reader = csv.reader(csv_file)
            # 读取表头
            header = next(csv_reader)
            # 读取所有打卡数据
            for row in csv_reader:
                if row:  # 跳过空行
                    daka_data.append(row)
        return header, daka_data
    except Exception as e:
        return header, f"读取CSV文件失败：{str(e)}"

# 定义根路由，访问网页时展示打卡数据
@app.route('/')
def show_daka_records():
    # 读取CSV表头和数据
    table_header, table_data = read_daka_csv()

    # 先在Python代码中完成类型判断，避免模板中使用isinstance
    is_error = False
    error_msg = ""
    daka_rows = []
    # 判断table_data是否为错误字符串（非列表即为错误信息）
    if isinstance(table_data, str):
        is_error = True
        error_msg = table_data
    else:
        daka_rows = table_data

    # 内嵌HTML模板，以表格形式展示数据（去掉了模板中的isinstance调用）
    html_template = """
    <!DOCTYPE html>
    <html lang="zh-CN">
    <head>
        <meta charset="UTF-8">
        <title>打卡记录展示</title>
        <style>
            /* 简单样式优化，让表格更美观 */
            body {
                font-family: Arial, sans-serif;
                margin: 20px;
                background-color: #f5f5f5;
            }
            h1 {
                color: #333;
                text-align: center;
            }
            table {
                width: 90%;
                margin: 0 auto;
                border-collapse: collapse;
                background-color: white;
                box-shadow: 0 2px 5px rgba(0,0,0,0.1);
            }
            th, td {
                padding: 12px 15px;
                text-align: left;
                border-bottom: 1px solid #ddd;
            }
            th {
                background-color: #007bff;
                color: white;
                font-weight: bold;
            }
            tr:hover {
                background-color: #f8f9fa;
            }
            .error {
                color: #dc3545;
                font-size: 18px;
                text-align: center;
                margin-top: 50px;
            }
        </style>
    </head>
    <body>
        <h1>打卡记录总览</h1>
        {% if is_error %}
            <!-- 若为错误信息，显示错误提示 -->
            <div class="error">{{ error_msg }}</div>
        {% else %}
            <!-- 正常展示表格数据 -->
            <table>
                <thead>
                    <tr>
                        {% for h in table_header %}
                            <th>{{ h }}</th>
                        {% endfor %}
                    </tr>
                </thead>
                <tbody>
                    {% for row in daka_rows %}
                        <tr>
                            {% for cell in row %}
                                <td>{{ cell }}</td>
                            {% endfor %}
                        </tr>
                    {% endfor %}
                </tbody>
            </table>
        {% endif %}
    </body>
    </html>
    """

    # 渲染模板并返回，传递预处理后的变量（不再传递isinstance函数）
    return render_template_string(
        html_template,
        table_header=table_header,
        is_error=is_error,
        error_msg=error_msg,
        daka_rows=daka_rows
    )

if __name__ == "__main__":
    # 运行Flask应用，对外可访问，端口10110
    app.run(host='0.0.0.0', port=8000, debug=True)