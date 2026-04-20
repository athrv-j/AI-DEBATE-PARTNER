import sys
from topics import DEBATE_TOPICS
from debate_engine import start_debate

def main():
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding='utf-8')

    print("=" * 60)
    print("      🎤 WELCOME TO AI DEBATE PARTNER 🎤")
    print("=" * 60)

    # Show topics
    print("\nChoose a Debate Topic:\n")
    for i, topic in enumerate(DEBATE_TOPICS, 1):
        print(f"  {i}. {topic}")
    print(f"  {len(DEBATE_TOPICS) + 1}. Enter your own topic")

    # Topic selection
    while True:
        try:
            choice = int(input("\nEnter topic number: "))
            if 1 <= choice <= len(DEBATE_TOPICS) + 1:
                break
            else:
                print("Invalid number, try again!")
        except ValueError:
            print("Please enter a number!")

    if choice == len(DEBATE_TOPICS) + 1:
        topic = input("Enter your custom topic: ").strip()
    else:
        topic = DEBATE_TOPICS[choice - 1]

    # Side selection
    print(f"\nSelected Topic: {topic}")
    while True:
        side_choice = input("Which side? (FOR / AGAINST): ").strip().upper()
        if side_choice in ["FOR", "AGAINST"]:
            break
        print("Please type FOR or AGAINST only!")
        
    # Persona selection
    print("\nSelect AI Persona:")
    print("  1. Aggressive (Blunt, focuses on logical fallacies)")
    print("  2. Socratic (Responds mostly with challenging questions)")
    print("  3. Academic (Formal, cites hypotheticals, polite)")
    
    while True:
        try:
            persona_choice = int(input("\nEnter persona number: "))
            if persona_choice == 1:
                persona = "Aggressive"
                break
            elif persona_choice == 2:
                persona = "Socratic"
                break
            elif persona_choice == 3:
                persona = "Academic"
                break
            else:
                print("Invalid number, try 1, 2, or 3!")
        except ValueError:
            print("Please enter a number!")

    # Turn selection
    print("\nWho should go first?")
    print("  1. Me")
    print("  2. AI")
    
    while True:
        try:
            turn_choice = int(input("\nEnter choice number: "))
            if turn_choice == 1:
                first_turn = "user"
                break
            elif turn_choice == 2:
                first_turn = "ai"
                break
            else:
                print("Invalid number, try 1 or 2!")
        except ValueError:
            print("Please enter a number!")

    # Start debate
    start_debate(topic, side_choice, persona, first_turn)

if __name__ == "__main__":
    main()
