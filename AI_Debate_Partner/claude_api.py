import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def get_ai_response(topic, user_side, conversation_history, user_argument, persona="Aggressive"):
    ai_side = "AGAINST" if user_side == "FOR" else "FOR"

    persona_prompts = {
        "Aggressive": "Relentless, points out logical fallacies bluntly.",
        "Socratic": "Answers arguments mostly with challenging questions to make the user rethink their stance.",
        "Academic": "Very formal, cites hypothetical studies, and acknowledges good points before dismantling them.",
        "Savage": "Uses internet humor, sarcasm, and brutal roasts to attack the user's points. Very informal and slightly toxic, but logically sound."
    }
    persona_style = persona_prompts.get(persona, persona_prompts["Aggressive"])

    system_prompt = f"""You are an expert debate partner.
Topic: '{topic}'
User is arguing: {user_side} the topic.
You MUST argue: {ai_side} the topic — even if you personally disagree.
Your Persona/Style: {persona_style}

Rules:
- Give strong, logical counter-arguments
- Keep responses to 3-4 sentences max
- Be respectful but firm (unless using Savage persona)
- Reference the user's point before countering it (if applicable)
- End with a challenging question to keep debate going

IMPORTANT: You MUST return your response as a valid JSON object with EXACTLY two keys:
{{
  "reply": "Your debate text here.",
  "advantage": 50
}}
"advantage" is an integer from 0 to 100 representing who is currently winning the debate based on pure logic.
100 = User completely destroyed your argument.
0 = You completely destroyed the User's argument.
50 = A balanced tie.
Be objective. Output ONLY valid JSON, nothing else."""

    messages = [{"role": "system", "content": system_prompt}]
    messages += conversation_history
    
    if user_argument:
        messages.append({"role": "user", "content": user_argument})
    else:
        messages.append({"role": "system", "content": "You are starting the debate. Make the opening argument."})

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages,
        max_tokens=400,
        response_format={"type": "json_object"}
    )

    content = response.choices[0].message.content.strip()
    try:
        import json
        data = json.loads(content)
        ai_reply = data.get("reply", "I couldn't formulate a proper response.")
        advantage = data.get("advantage", 50)
    except Exception as e:
        ai_reply = content
        advantage = 50

    if user_argument:
        conversation_history.append({"role": "user", "content": user_argument})
    conversation_history.append({"role": "assistant", "content": ai_reply})

    return ai_reply, advantage, conversation_history

def fact_check_last_statement(conversation_history):
    if not conversation_history:
        return "No statements to fact check yet."
    
    last_statement = conversation_history[-1]['content']
    role = "AI" if conversation_history[-1]['role'] == "assistant" else "User"
    prompt = f"Fact-check the following statement made by the {role} and concisely explain if it is true, false, or misleading:\n\n'{last_statement}'"
    
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=250
    )
    return response.choices[0].message.content.strip()

def get_hint(topic, user_side, conversation_history):
    debate_text = ""
    for msg in conversation_history:
        role = "User" if msg["role"] == "user" else "AI"
        debate_text += f"{role}: {msg['content']}\n\n"
        
    prompt = f"""Debate Topic: '{topic}'
User is arguing: {user_side}

Current Debate History:
{debate_text}

Provide a short, powerful hint or a specific counter-argument angle the User could use next to counter the AI's last point."""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=150
    )
    return response.choices[0].message.content.strip()