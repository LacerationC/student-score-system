from flask import Flask, request, render_template
import pyodbc
import json
from decimal import Decimal

app = Flask(__name__)

# 数据库连接
def get_db_connection():
    conn = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        "SERVER=localhost;"
        "DATABASE=StudentScoreDB;"
        "UID=sa;"
        "PWD=1996102"  # 这里改成你自己的密码！
    )
    return conn

# 自定义 Decimal 转 JSON 编码器（解决分数报错问题）
class DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        return super().default(obj)

# 根据学号查询成绩
@app.route('/api/score', methods=['GET'])
def get_score_by_student():
    student_id = request.args.get('student_id')

    if not student_id:
        return jsonify({"error": "请输入学号"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()

    query = '''
        SELECT s.Name, c.CourseName, sc.Score
        FROM Student s
        JOIN Score sc ON s.StudentID = sc.StudentID
        JOIN Course c ON sc.CourseID = c.CourseID
        WHERE s.StudentID = ?
    '''
    cursor.execute(query, student_id)

    columns = [column[0] for column in cursor.description]
    result = []
    for row in cursor.fetchall():
        result.append(dict(zip(columns, row)))

    conn.close()


    # 返回中文正常显示的 JSON
    return app.response_class(
        response=json.dumps(result, ensure_ascii=False, cls=DecimalEncoder),
        status=200,
        mimetype='application/json; charset=utf-8'
    )


@app.route('/')
def index():
    return render_template('index.html')

if __name__ == '__main__':
    app.run(debug=True)