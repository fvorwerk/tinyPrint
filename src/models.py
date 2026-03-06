import sqlite3
from datetime import datetime

class Task:
    def __init__(self, id=None, title='', description='', status='to do', estimated_time=0, created_at=None):
        self.id = id
        self.title = title
        self.description = description
        self.status = status
        self.estimated_time = estimated_time
        self.created_at = created_at or datetime.now()

    @staticmethod
    def init_db():
        conn = sqlite3.connect('tasks.db')
        c = conn.cursor()
        c.execute('''CREATE TABLE IF NOT EXISTS tasks (
                        id INTEGER PRIMARY KEY,
                        title TEXT NOT NULL,
                        description TEXT DEFAULT '',
                        status TEXT DEFAULT 'to do',
                        estimated_time INTEGER DEFAULT 0,
                        created_at TEXT
                     )''')
        conn.commit()
        conn.close()

    @staticmethod
    def get_all():
        conn = sqlite3.connect('tasks.db')
        c = conn.cursor()
        c.execute('SELECT * FROM tasks ORDER BY created_at DESC')
        rows = c.fetchall()
        conn.close()
        return [Task(*row) for row in rows]

    @staticmethod
    def get_by_id(task_id):
        conn = sqlite3.connect('tasks.db')
        c = conn.cursor()
        c.execute('SELECT * FROM tasks WHERE id = ?', (task_id,))
        row = c.fetchone()
        conn.close()
        return Task(*row) if row else None

    def save(self):
        conn = sqlite3.connect('tasks.db')
        c = conn.cursor()
        if self.id:
            c.execute('UPDATE tasks SET title=?, description=?, status=?, estimated_time=? WHERE id=?',
                      (self.title, self.description, self.status, self.estimated_time, self.id))
        else:
            c.execute('INSERT INTO tasks (title, description, status, estimated_time, created_at) VALUES (?, ?, ?, ?, ?)',
                      (self.title, self.description, self.status, self.estimated_time, self.created_at.isoformat()))
            self.id = c.lastrowid
        conn.commit()
        conn.close()

    @staticmethod
    def delete(task_id):
        conn = sqlite3.connect('tasks.db')
        c = conn.cursor()
        c.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
        conn.commit()
        conn.close()