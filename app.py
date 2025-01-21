import requests
import json
from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit
import os
os.environ['R_HOME'] = r'C:\Program Files\R\R-4.4.2' 
import rpy2.robjects as robjects
import io
import sys

OLLAMA_API_URL = "http://localhost:11434/v1/chat/completions"

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret!'
socketio = SocketIO(app, cors_allowed_origins="*")

def get_ollama_response(message):
    # Make a request to Ollama model API
    payload = {
        "messages": [{"role": "user", "content": message}],
        "model": "llama3.2",
        "stream": True  # Enable streaming
    }
    print("Called API")
    
    response = requests.post(OLLAMA_API_URL, json=payload, stream=True)
    
    if response.status_code != 200:
        print(f"Request failed with status code: {response.status_code}")
        print(response.text)
        return "Error: Unable to process request."
    
    buffer = ""
    for chunk in response.iter_content(chunk_size=None, decode_unicode=True):
        if chunk:
            buffer += chunk
            lines = buffer.split('\n')
            for line in lines[:-1]:  # Process all complete lines
                if line.strip() == "":
                    continue  # Skip empty lines
                if line.startswith("data: "):
                    line = line[6:]  # Remove the 'data: ' prefix
                try:
                    json_data = json.loads(line)
                    content = json_data.get('choices', [{}])[0].get('delta', {}).get('content', "")
                    yield content  # Yield content for real-time streaming
                except json.JSONDecodeError as e:
                    break
            buffer = lines[-1]  # Keep the last incomplete line for the next iteration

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

@app.route('/ai_integration')
def ai_integration():
    print("AI Integration page accessed")
    return render_template('ai_integration.html')

# Route to run R code
@app.route('/run-r-code', methods=['POST'])
def run_r_code():
    # Get R code from the request
    data = request.get_json()
    code = data.get('code', '')
    
    if not code:
        return jsonify({'error': 'No code provided'}), 400
    
    try:
        # Execute the R code
        old_stdout = sys.stdout  # Save the original stdout
        new_stdout = io.StringIO()  # Create a StringIO object to capture output
        sys.stdout = new_stdout  # Redirect stdout to the StringIO object
        
        robjects.r(code)
        
        sys.stdout = old_stdout

        # Get the output as a string
        output = new_stdout.getvalue()
        print(type(output))
        return jsonify({'result': output})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@socketio.on('send_message')
def handle_send_message(data):
    user_input = data['user_input']
    print(f"User input received: {user_input}")
    response_generator = get_ollama_response(user_input+". Very short response only. You are R programming Tutor")
    for response_chunk in response_generator:
        emit('receive_message', {'message': response_chunk}, broadcast=False)

@app.route('/r_integration')
def r_integration():
    print("R Integration page accessed")
    return render_template('r_integration.html')

@app.route('/load-lesson/<path:lesson_path>')
def load_lesson(lesson_path):
    lesson_file = os.path.join('syllabus', lesson_path)
    if os.path.exists(lesson_file):
        with open(lesson_file, 'r', encoding='utf-8') as f:
            return f.read()
    else:
        return "Lesson not found", 404

if __name__ == '__main__':
    socketio.run(app, debug=True)