import json
from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_socketio import SocketIO, emit
import os
import io
import sqlite3
os.environ['R_HOME'] = r'C:\Program Files\R\R-4.4.2' 
import rpy2.robjects as robjects
import subprocess
import sys

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret!'
socketio = SocketIO(app, cors_allowed_origins="*")

def get_db_connection():
    conn = sqlite3.connect('exercises.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def home():
    print("Home page accessed")
    return render_template('index.html')

@app.route('/tutorials')
def tutorials():
    print("Tutorials page accessed")
    return render_template('tutorials.html')

@app.route('/exercises')
def exercises():
    print("Exercises page accessed")
    return render_template('exercises.html')

@app.route('/load-exercise/<module>')
def load_exercise(module):
    conn = get_db_connection()
    questions = conn.execute('SELECT * FROM questions WHERE module = ?', (module,)).fetchall()
    conn.close()

    questions_list = []
    for question in questions:
        q_dict = dict(question)
        if q_dict['options']:
            q_dict['options'] = json.loads(q_dict['options'])
        questions_list.append(q_dict)

    return jsonify(questions_list)

@app.route('/ai_integration')
def ai_integration():
    print("AI Integration page accessed")
    return render_template('ai_integration.html')

@app.route('/run-r-code', methods=['POST'])
def run_r_code():
    data = request.get_json()
    code = data.get('code', '')
    
    if not code:
        return jsonify({'error': 'No code provided'}), 400
    
    try:
        old_stdout = sys.stdout
        new_stdout = io.StringIO()
        sys.stdout = new_stdout
        
        robjects.r(code)
        
        sys.stdout = old_stdout

        output = new_stdout.getvalue()
        return jsonify({'result': output})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/ai-explain-code', methods=['POST'])
def ai_explain_code():
    data = request.get_json()
    code = data.get('code', '')
    
    if not code:
        return jsonify({'error': 'No code provided'}), 400
    
    try:
        # Run the AI explanation in a subprocess
        process = subprocess.Popen(['python', 'ai_response.py', f'R code:\n{code}\n'+"Explain the R program given to you"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        output, error = process.communicate()
        
        if process.returncode != 0:
            raise Exception(error)
        
        return jsonify({'explanation': output.strip()})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@socketio.on('send_message')
def handle_send_message(data):
    user_input = data['user_input']
    print(f"User input received: {user_input}")
    
    # Run the AI response in a subprocess
    process = subprocess.Popen(['python', 'ai_response.py', user_input], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    
    while True:
        output = process.stdout.readline()
        if output == '' and process.poll() is not None:
            break
        if output:
            emit('receive_message', {'message': output}, broadcast=False)
    
    rc = process.poll()
    if rc != 0:
        error_output = process.stderr.read()
        emit('receive_message', {'message': f"Error: {error_output}"}, broadcast=False)

@app.route('/r_integration')
def r_integration():
    print("R Integration page accessed")
    return render_template('r_integration.html')

@app.route('/tutorials/<path:lesson_path>')
def load_lesson(lesson_path):
    lesson_file = os.path.join('syllabus', lesson_path)
    if os.path.exists(lesson_file):
        with open(lesson_file, 'r', encoding='utf-8') as f:
            lesson_content = f.read()
        return render_template('tutorials.html', lesson_content=lesson_content)
    else:
        return "Lesson not found", 404
    
if __name__ == '__main__':
    socketio.run(app, debug=True, port=5727)