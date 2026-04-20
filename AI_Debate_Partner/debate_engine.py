import os
from dotenv import load_dotenv
from groq import Groq
import pyttsx3

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

from claude_api import get_ai_response, fact_check_last_statement, get_hint

def start_debate(topic, user_side, persona="Aggressive", first_turn="user"):
    print(f"\n{'='*60}")
    print(f"TOPIC: {topic}")
    print(f"Your Side : {user_side}")
    ai_side = "AGAINST" if user_side == "FOR" else "FOR"
    print(f"AI Side   : {ai_side} ({persona} Persona)")
    print(f"{'='*60}\n")
    print("Commands: 'quit' to end | 'score' to evaluate")
    print("          'hint' for help | 'factcheck' to verify last statement\n")

    # Initialize TTS engine
    try:
        tts_engine = pyttsx3.init()
        # Change the voice to the second option (usually female on Windows)
        voices = tts_engine.getProperty('voices')
        if len(voices) > 1:
            tts_engine.setProperty('voice', voices[1].id)
    except Exception as e:
        tts_engine = None
        print("Note: Voice synthesis not available.")
    
    

    conversation_history = []
    round_num = 1
    
    if first_turn == "ai":
        print("\n🤖 AI is thinking...\n")
        try:
            ai_reply, advantage, conversation_history = get_ai_response(
                topic, user_side, conversation_history, None, persona
            )
            print(f"AI Opening Argument ({persona}):\n{ai_reply}\n")
            print("-" * 60)
            
            # Text-to-Speech
            if tts_engine:
                tts_engine.say(ai_reply)
                tts_engine.runAndWait()
                
        except Exception as e:
            print(f"Error occurred: {e}\n")

    while True:
        user_input = input(f"Round {round_num} - Your Argument: ").strip()

        if user_input.lower() == 'quit':
            print("\nDebate ended. Well done!")
            break

        if user_input.lower() == 'score':
            evaluate_debate(topic, conversation_history)
            break
            
        if user_input.lower() == 'factcheck':
            print("\n🔍 Fact-checking...")
            try:
                fact_check_result = fact_check_last_statement(conversation_history)
                print(f"Fact-Check Result:\n{fact_check_result}\n")
            except Exception as e:
                print(f"Error during fact-check: {e}\n")
            continue
            
        if user_input.lower() == 'hint':
            print("\n💡 Generating hint...")
            try:
                hint_result = get_hint(topic, user_side, conversation_history)
                print(f"Hint:\n{hint_result}\n")
            except Exception as e:
                print(f"Error getting hint: {e}\n")
            continue

        if not user_input:
            print("Please type something!")
            continue

        print("\n🤖 AI is thinking...\n")

        try:
            ai_reply, advantage, conversation_history = get_ai_response(
                topic, user_side, conversation_history, user_input, persona
            )
            print(f"AI Counter-Argument ({persona}):\n{ai_reply}\n")
            print("-" * 60)
            
            # Text-to-Speech
            if tts_engine:
                tts_engine.say(ai_reply)
                tts_engine.runAndWait()
                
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
    
    scorecard = response.choices[0].message.content

    print("=" * 60)
    print("         📊 DEBATE SCORECARD")
    print("=" * 60)
    print(scorecard)
    
    # Export Transcript and Scorecard
    export_filename = "debate_transcript.md"
    try:
        with open(export_filename, "w", encoding="utf-8") as f:
            f.write(f"# Debate Transcript\n\n**Topic:** {topic}\n\n")
            f.write("## Conversation History\n\n")
            f.write(debate_text)
            f.write("\n## Final Scorecard\n\n")
            f.write(scorecard)
        print(f"\n💾 Debate transcript and scorecard saved to {export_filename}!")
    except Exception as e:
        print(f"\nFailed to save transcript: {e}")