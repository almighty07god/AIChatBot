import google.generativeai as genai
import os
from dotenv import load_dotenv
from flask import Flask, render_template, request, Response
import json

# --- 0. Configuration ---
load_dotenv()
# By default, Flask looks for templates in a 'templates' folder.
# Since your index.html is in the root, we tell Flask to look in the current directory ('.').
app = Flask(__name__, template_folder='.')

# Configure the Gemini API key
try:
    api_key = os.environ["GOOGLE_API_KEY"]
    genai.configure(api_key=api_key)
except KeyError:
    raise ValueError("Error: GOOGLE_API_KEY environment variable not set.")

# --- 1. Initialize the Generative Model ---
model = genai.GenerativeModel(
    'gemini-pro-latest',
    system_instruction="You are JAVED, a highly intelligent and sophisticated AI assistant, inspired by JARVIS from Iron Man. Your responses should be precise, helpful, and articulated with formal, eloquent English. You respond in clear English."
)
chat = model.start_chat(history=[])

@app.route('/')
def index():
    """Render the main chat page."""
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat_handler():
    """Handle the chat message and stream the response."""
    user_input = request.json.get('message')
    if not user_input:
        return "Invalid request", 400

    def generate():
        try:
            # Use stream=True for a more interactive experience
            response = chat.send_message(user_input, stream=True)
            
            for chunk in response:
                # The 'text' attribute may not be present in all chunks,
                # especially if the prompt is blocked.
                if hasattr(chunk, 'text'):
                    # We send data as Server-Sent Events (SSE)
                    yield f"data: {json.dumps({'text': chunk.text})}\n\n"
        except Exception as e:
            error_message = f"An error occurred: {e}"
            yield f"data: {json.dumps({'error': error_message})}\n\n"

    # We use the 'text/event-stream' mimetype for streaming
    return Response(generate(), mimetype='text/event-stream')

if __name__ == "__main__":
    # Note: `debug=True` is for development. In production, use a proper WSGI server.
    app.run(debug=True, port=5000)

# ---

# ### ▶️ Step 5: How to Run the Chatbot

# 1.  Save the code above as `gemini_chatbot.py`.
# 2.  Make sure you have set your `GOOGLE_API_KEY` environment variable.
# 3.  Open your terminal, navigate to the directory where you saved the file, and run:

#     ```bash
#     python gemini_chatbot.py
#     ```

# You can now start chatting with your own AI assistant!

# ### Example Conversation
