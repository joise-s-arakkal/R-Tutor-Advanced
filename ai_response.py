import requests
import json
import sys

OLLAMA_API_URL = "http://localhost:11434/v1/chat/completions"

def get_ollama_response(message):
    payload = {
        "messages": [{"role": "user", "content": message}],
        "model": "llama3.2",
        "stream": True
    }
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
            for line in lines[:-1]:
                if line.strip() == "":
                    continue
                if line.startswith("data: "):
                    line = line[6:]
                try:
                    json_data = json.loads(line)
                    content = json_data.get('choices', [{}])[0].get('delta', {}).get('content', "")
                    print(content, end='', flush=True)  # Print content for real-time streaming
                except json.JSONDecodeError as e:
                    break
            buffer = lines[-1]

if __name__ == "__main__":
    if len(sys.argv) > 1:
        user_input = sys.argv[1]
        get_ollama_response(user_input + ". Very short response only. You are R programming teacher.")