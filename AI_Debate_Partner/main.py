from topics import DEBATE_TOPICS
from debate_engine import start_debate

def main():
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

    # Start debate
    start_debate(topic, side_choice)

if __name__ == "__main__":
    main()
