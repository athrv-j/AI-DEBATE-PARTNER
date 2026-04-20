import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq(api_key=os.getenv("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"))

from claude_api import get_ai_response

def start_debate(topic, user_side):
    print(f"\n{'='*60}")
    print(f"TOPIC: {topic}")
    print(f"Your Side : {user_side}")
    ai_side = "AGAINST" if user_side == "FOR" else "FOR"
    print(f"AI Side   : {ai_side}")
    print(f"{'='*60}\n")
    print("Commands: 'quit' to end | 'score' to evaluate\n")

    conversation_history = []
    round_num = 1

    while True:
        user_input = input(f"Round {round_num} - Your Argument: ").strip()

        if user_input.lower() == 'quit':
            print("\nDebate ended. Well done!")
            break

        if user_input.lower() == 'score':
            evaluate_debate(topic, conversation_history)
            break

        if not user_input:
            print("Please type something!")
            continue

        print("\n🤖 AI is thinking...\n")

        try:
            ai_reply, conversation_history = get_ai_response(
                topic, user_side, conversation_history, user_input
            )
            print(f"AI Counter-Argument:\n{ai_reply}\n")
            print("-" * 60)
            round_num += 1

        except Exception as e:
            print(f"Error occurred: {e}\n")


def evaluate_debate(topic, conversation_history):
    print("\n📊 Evaluating debate...\n")

    debate_text = ""
    for msg in conversation_history:
        role = "User" if msg["role"] == "user" else "AI"
        debate_text += f"{role}: {msg['content']}\n\n"

    prompt = f"""Debate Topic: '{topic}'

{debate_text}

Evaluate this debate and give:
1. User Score out of 10 (Logic, Evidence, Persuasiveness)
2. AI Score out of 10
3. Who argued better and why
4. One improvement tip for the user"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=400
    )

    print("=" * 60)
    print("         📊 DEBATE SCORECARD")
    print("=" * 60)
    print(response.choices[0].message.content)