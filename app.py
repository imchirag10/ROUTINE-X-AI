import os
import json
import sqlite3
import urllib.parse
from datetime import datetime
from flask import Flask, render_template, request, jsonify
from google import genai
from google.genai import types
from database import DB_FILE, init_db

app = Flask(__name__)
init_db()

# Initialize the Gemini Client Engine
# Securely paste your copied API Key string directly between the quotes below
GEMINI_API_KEY = "AIzaSyAD1l29xD1KL1mz0sn6avy7SBGK8YMkPI4"
ai_client = genai.Client(api_key=GEMINI_API_KEY)

def conversational_ai_brain(user_input, username):
    """
    Passes user voice tokens through Gemini AI to parse intents 
    or respond conversationally.
    """
    current_time = datetime.now().strftime("%I:%M %p")
    current_date = datetime.now().strftime("%A, %B %d, %Y")
    
    # SYSTEM INSTRUCTIONS: Tells the AI how to think and structure its output
    system_rules = f"""
    You are 'Routine X', an advanced AI desktop chatbot companion created for {username}.
    Current Time Context: {current_time}
    Current Date Context: {current_date}
    
    CRITICAL INSTRUCTION:
    You have two ways to respond depending on what the user says:
    
    1. If the user asks you to open a website (like YouTube, Google, GitHub, Instagram, etc.), or tells you to play a song/video, you MUST reply ONLY with a structured JSON command block. Do not add conversational text around it.
       Format rules for system automation triggers:
       - Website action: {{"action": "open_website", "url": "https://url-here", "say": "Confirmation text"}}
       - Media action: {{"action": "play_music", "query": "song name", "say": "Confirmation text"}}
    
    2. For ANY OTHER conversational prompt (questions, greetings, jokes, study help, explanations), respond normally in short, clear sentences (1-3 sentences maximum) so it sounds natural when read out loud. Do not use markdown bolding (**) or list items in your text.
    """
    
    try:
        # Request generation using the recommended Gemini 2.5 Flash model
        response = ai_client.models.generate_content(
            model='gemini-2.5-flash',
            contents=user_input,
            config=types.GenerateContentConfig(
                system_instruction=system_rules,
                temperature=0.7,
                max_output_tokens=150
            )
        )
        
        ai_response_text = response.text.strip()
        print(f"🤖 [Gemini Brain Raw Output]: {ai_response_text}")

        # Attempt to check if Gemini returned an automation JSON block
        if ai_response_text.startswith("{") and ai_response_text.endswith("}"):
            command_data = json.loads(ai_response_text)
            
            if command_data.get("action") == "open_website":
                return {
                    "action": "open_website",
                    "data": {"url": command_data.get("url")},
                    "narration": command_data.get("say")
                }
            elif command_data.get("action") == "play_music":
                return {
                    "action": "play_music",
                    "data": {"query": command_data.get("query")},
                    "narration": command_data.get("say")
                }

        # Otherwise, handle it purely as a standard chatbot conversation string
        return {
            "action": "speak",
            "data": {},
            "narration": ai_response_text
        }

    except Exception as e:
        print(f"❌ [AI Error]: Engine processing exception: {e}")
        return {
            "action": "speak",
            "data": {},
            "narration": "My communication channels encountered an issue. Please verify your API Key configuration."
        }


@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/save_schedule', methods=['POST'])
def save_schedule():
    data = request.json
    timetable = data.get('timetable', [])
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM schedule")
        for item in timetable:
            cursor.execute("INSERT INTO schedule (task_name, trigger_time) VALUES (?, ?)", (item['task'], item['time']))
        conn.commit()
    return jsonify({"status": "success", "message": f"Successfully serialized {len(timetable)} tasks to routine_x.db"})

@app.route('/api/command', methods=['POST'])
def process_command():
    data = request.json
    user_command = data.get('command', '').strip()
    username = data.get('username', 'Developer')

    print(f"📡 [User Voice Input]: '{user_command}'")
    
    # Run the advanced conversational AI processing track
    response_payload = conversational_ai_brain(user_command, username)
    return jsonify(response_payload)

if __name__ == '__main__':
    app.run(debug=True, port=5000)