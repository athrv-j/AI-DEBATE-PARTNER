import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq(api_key=os.getenv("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"))

def get_ai_response(topic, user_side, conversation_history, user_argument):
    ai_side = "AGAINST" if user_side == "FOR" else "FOR"

    system_prompt = f"""You are an expert debate partner.
Topic: '{topic}'
User is arguing: {user_side} the topic.
You MUST argue: {ai_side} the topic — even if you personally disagree.

Rules:
- Give strong, logical counter-arguments
- Keep responses to 3-4 sentences max
- Be respectful but firm
- Reference the user's point before countering it
- End with a challenging question to keep debate going"""

    messages = [{"role": "system", "content": system_prompt}]
    messages += conversation_history
    messages.append({"role": "user", "content": user_argument})

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages,
        max_tokens=300
    )

    ai_reply = response.choices[0].message.content.strip()

    conversation_history.append({"role": "user", "content": user_argument})
    conversation_history.append({"role": "assistant", "content": ai_reply})

    return ai_reply, conversation_history