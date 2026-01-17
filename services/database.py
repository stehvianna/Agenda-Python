import sqlite3
from pathlib import Path
from typing import Dict, Optional, Any

ROOT_DIR = Path(__file__).resolve().parent
DB_FILE = ROOT_DIR / 'agenda.db'

def get_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.execute('PRAGMA foreign_keys = ON;')
    return conn

def create_tables():
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS "login" (
                username TEXT PRIMARY KEY NOT NULL,
                email TEXT NOT NULL,
                password TEXT NOT NULL
            );
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS "tasks" (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                name TEXT NOT NULL,
                description TEXT NOT NULL,
                date TEXT NOT NULL,
                time TEXT NOT NULL,
                status BOOLEAN NOT NULL CHECK (status IN (0, 1)),
                FOREIGN KEY(username) REFERENCES login(username) ON DELETE CASCADE
            );
        ''')
        conn.commit()

#create user
def create_user(username: str, email: str, password: str) -> None:
    with get_connection() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute('''
                SELECT * FROM login WHERE username = ? ;
            ''', (username,)
            )
            row = cursor.fetchone()
            if row is None:
                cursor.execute('''
                    INSERT INTO login (username, email, password) VALUES (?, ?, ?);
                ''', (username, email, password)
                )
                conn.commit()
            else:
                print(f'User {username} already exists.')
        except sqlite3.IntegrityError as e:
            print(f'Failed to create new user: {e}')


#change password
def change_password(username: str, email: Optional[str] = None, password: Optional[str] = None) -> None:
    with get_connection() as conn:
        cursor = conn.cursor()
        if email:
            cursor.execute('''
                UPDATE login SET password = ? WHERE username = ? AND password = ?;
            ''', (password, username, password)
            )
            cursor.execute('''
                UPDATE login SET email = ? AND password = ? WHERE username = ? AND password = ?;
            ''', (email, password, username, password)
            )
        if password:
            cursor.execute('''
                UPDATE login SET password = ? WHERE username = ?;
            ''', (password, username)
            )
        conn.commit()

#delete user
def delete_user(username: str, password: str) -> None:
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            DELETE FROM login WHERE username = ? AND password = ?;
        ''', (username, password)
        )
        conn.commit()

#create task
def create_task(username: str, name: str, description: str, date: str, time: str, status: bool) -> None:
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO tasks (username, name, description, date, time, status) VALUES (?, ?, ?, ?, ?, ?);
        ''', (username, name, description, date, time, int(status),)
        )
        conn.commit()

#list tasks
def list_tasks(username: str) -> Dict[int, Dict[str, Any]]:
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM tasks WHERE username = ?;
        ''', (username,)
        )
        rows = cursor.fetchall()
        tasks = {}
        for row in rows:
            tasks[row[0]] = {
                'name': row[2],
                'description': row[3],
                'date': row[4],
                'time': row[5],
                'status': bool(row[6])
            }
        return tasks

#update task
def update_task(task_id: int, name: Optional[str] = None, description: Optional[str] = None,
                date: Optional[str] = None, time: Optional[str] = None,
                status: Optional[bool] = None) -> None:
    with get_connection() as conn:
        cursor = conn.cursor()
        if name:
            cursor.execute('''
                UPDATE tasks SET name = ? WHERE id = ?;
            ''', (name, task_id)
            )
        if description:
            cursor.execute('''
                UPDATE tasks SET description = ? WHERE id = ?;
            ''', (description, task_id)
            )
        if date:
            cursor.execute('''
                UPDATE tasks SET date = ? WHERE id = ?;
            ''', (date, task_id)
            )
        if time:
            cursor.execute('''
                UPDATE tasks SET time = ? WHERE id = ?;
            ''', (time, task_id)
            )
        if status is not None:
            cursor.execute('''
                UPDATE tasks SET status = ? WHERE id = ?;
            ''', (status, task_id)
            )
        conn.commit()

#delete task
def delete_task(task_id: int) -> None:
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            DELETE FROM tasks WHERE id = ?;
        ''', (task_id,)
        )
        conn.commit()

if __name__ == '__main__':
    create_tables()