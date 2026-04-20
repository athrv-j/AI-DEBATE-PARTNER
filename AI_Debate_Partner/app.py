import os
import uuid
from flask import Flask, request, jsonify, render_template, session
from dotenv import load_dotenv
from claude_api import get_ai_response, fact_check_last_statement, get_hint
from groq import Groq
from topics import DEBATE_TOPICS

load_dotenv()

app = Flask(__name__)
app.secret_key = os.urandom(24)

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# In-memory session store: { session_id: { topic, user_side, persona, conversation_history } }
debate_sessions = {}


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/topics', methods=['GET'])
def get_topics():
    return jsonify({'topics': DEBATE_TOPICS})


@app.route('/api/start', methods=['POST'])
def start_debate():
    data = request.get_json()
    topic = data.get('topic', '').strip()
    user_side = data.get('user_side', 'FOR').upper()
    persona = data.get('persona', 'Aggressive')
    first_turn = data.get('first_turn', 'user')

    if not topic:
        return jsonify({'error': 'Topic is required.'}), 400

    session_id = str(uuid.uuid4())
    debate_sessions[session_id] = {
        'topic': topic,
        'user_side': user_side,
        'persona': persona,
        'conversation_history': []
    }

    response_data = {
        'session_id': session_id,
        'topic': topic,
        'user_side': user_side,
        'ai_side': 'AGAINST' if user_side == 'FOR' else 'FOR',
        'persona': persona,
        'first_turn': first_turn,
        'ai_opening': None
    }

    # If AI goes first, generate opening argument
    if first_turn == 'ai':
        try:
            sess = debate_sessions[session_id]
            ai_reply, advantage, updated_history = get_ai_response(
                sess['topic'], sess['user_side'],
                sess['conversation_history'], None, sess['persona']
            )
            debate_sessions[session_id]['conversation_history'] = updated_history
            response_data['ai_opening'] = ai_reply
            response_data['advantage'] = advantage
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    return jsonify(response_data)


@app.route('/api/argue', methods=['POST'])
def argue():
    data = request.get_json()
    session_id = data.get('session_id')
    user_argument = data.get('argument', '').strip()

    if not session_id or session_id not in debate_sessions:
        return jsonify({'error': 'Invalid or expired session.'}), 400
    if not user_argument:
        return jsonify({'error': 'Argument cannot be empty.'}), 400

    sess = debate_sessions[session_id]

    try:
        ai_reply, advantage, updated_history = get_ai_response(
            sess['topic'], sess['user_side'],
            sess['conversation_history'], user_argument, sess['persona']
        )
        debate_sessions[session_id]['conversation_history'] = updated_history
        return jsonify({'ai_reply': ai_reply, 'advantage': advantage})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/hint', methods=['POST'])
def hint():
    data = request.get_json()
    session_id = data.get('session_id')

    if not session_id or session_id not in debate_sessions:
        return jsonify({'error': 'Invalid or expired session.'}), 400

    sess = debate_sessions[session_id]
    if not sess['conversation_history']:
        return jsonify({'hint': 'Start the debate first before asking for a hint!'})

    try:
        hint_text = get_hint(sess['topic'], sess['user_side'], sess['conversation_history'])
        return jsonify({'hint': hint_text})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/factcheck', methods=['POST'])
def factcheck():
    data = request.get_json()
    session_id = data.get('session_id')

    if not session_id or session_id not in debate_sessions:
        return jsonify({'error': 'Invalid or expired session.'}), 400

    sess = debate_sessions[session_id]
    if not sess['conversation_history']:
        return jsonify({'result': 'No statements to fact-check yet.'})

    try:
        result = fact_check_last_statement(sess['conversation_history'])
        return jsonify({'result': result})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/score', methods=['POST'])
def score():
    data = request.get_json()
    session_id = data.get('session_id')

    if not session_id or session_id not in debate_sessions:
        return jsonify({'error': 'Invalid or expired session.'}), 400

    sess = debate_sessions[session_id]
    if not sess['conversation_history']:
        return jsonify({'error': 'No debate to evaluate yet.'}), 400

    debate_text = ""
    for msg in sess['conversation_history']:
        role = "User" if msg["role"] == "user" else "AI"
        debate_text += f"{role}: {msg['content']}\n\n"

    prompt = f"""Debate Topic: '{sess['topic']}'

{debate_text}

Evaluate this debate and give:
1. User Score out of 10 (Logic, Evidence, Persuasiveness)
2. AI Score out of 10
3. Who argued better and why
4. One improvement tip for the user"""

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=500
        )
        scorecard = response.choices[0].message.content
        # Clean up session after scoring
        del debate_sessions[session_id]
        return jsonify({'scorecard': scorecard, 'topic': sess['topic']})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, port=5000)
