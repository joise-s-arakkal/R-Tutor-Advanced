# populate_db.py
import sqlite3
import json

def insert_question(module, question, type, options, answer):
    conn = sqlite3.connect('exercises.db')
    c = conn.cursor()

    # Convert options to JSON string if necessary
    if isinstance(options, list):
        options = json.dumps(options)

    c.execute('''
        INSERT INTO questions (module, question, type, options, answer)
        VALUES (?, ?, ?, ?, ?)
    ''', (module, question, type, options, answer))

    conn.commit()
    conn.close()

if __name__ == '__main__':
    # Insert sample questions
    insert_question(
        module='mod-1',
        question='What is the capital of France?',
        type='mcq',
        options=[{'option': 'Berlin'}, {'option': 'Madrid'}, {'option': 'Paris'}, {'option': 'Lisbon'}],
        answer='Paris'
    )

    insert_question(
        module='mod-1',
        question='What is 2 + 2?',
        type='fill_in_the_blank',
        options=None,
        answer='4'
    )