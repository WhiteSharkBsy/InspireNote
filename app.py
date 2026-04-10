from flask import Flask, render_template, request, jsonify
import sqlite3
import os

app = Flask(__name__)

# 1. 初始化数据库函数（创建表）
def init_db():
    conn = sqlite3.connect('notes.db') # 数据库文件会自动生成
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

# 2. 路由：访问首页
@app.route('/')
def index():
    return render_template('index.html')

# 3. API：获取所有便签（供前端JS调用）
@app.route('/api/notes', methods=['GET'])
def get_notes():
    conn = sqlite3.connect('notes.db')
    conn.row_factory = sqlite3.Row  # 让返回结果可以像字典一样访问
    c = conn.cursor()
    c.execute("SELECT id, content FROM notes ORDER BY created_at DESC")
    notes = [dict(row) for row in c.fetchall()]
    conn.close()
    return jsonify(notes)

# 4. API：新增便签
@app.route('/api/notes', methods=['POST'])
def add_note():
    data = request.get_json()
    content = data.get('content', '').strip()
    if content:
        conn = sqlite3.connect('notes.db')
        c = conn.cursor()
        c.execute("INSERT INTO notes (content) VALUES (?)", (content,))
        conn.commit()
        note_id = c.lastrowid
        conn.close()
        return jsonify({'id': note_id, 'content': content}), 201
    return jsonify({'error': '内容不能为空'}), 400

# 5. API：删除便签
@app.route('/api/notes/<int:note_id>', methods=['DELETE'])
def delete_note(note_id):
    conn = sqlite3.connect('notes.db')
    c = conn.cursor()
    c.execute("DELETE FROM notes WHERE id = ?", (note_id,))
    conn.commit()
    conn.close()
    return '', 204

if __name__ == '__main__':
    # 启动前确保数据库表存在
    if not os.path.exists('notes.db'):
        init_db()
        print("数据库初始化完成！")
    app.run(debug=True) # debug模式：代码改了自动重启，方便调试