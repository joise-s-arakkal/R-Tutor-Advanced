# db_setup.py
import sqlite3

def init_db():
    conn = sqlite3.connect('exercises.db')
    c = conn.cursor()

    # Create table for questions
    c.execute('''
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            module TEXT NOT NULL,
            question TEXT NOT NULL,
            type TEXT NOT NULL,
            options TEXT,  -- JSON string for multiple choice options
            answer TEXT NOT NULL
        )
    ''')

    conn.commit()
    conn.close()

if __name__ == '__main__':
    init_db()