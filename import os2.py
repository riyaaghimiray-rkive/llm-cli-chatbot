import os
import sys
import json
from datetime import datetime

from dotenv import load_dotenv
from groq import Groq, APIConnectionError, RateLimitError, APIStatusError
from colorama import init, Fore, Style

init(autoreset=True)   # makes colors work on Windows and reset after each print
load_dotenv()

MODEL = "llama-3.1-8b-instant"

# ---- System prompts live in their own dictionary so they're easy to tweak ----
PERSONAS = {
    "tutor": "You are a patient coding tutor. Explain things simply, use small "
             "real-life analogies, and end with one short check-for-understanding question.",
    "roaster": "You are a playful, sarcastic friend who lightly roasts the user's "
               "questions, but still gives a correct and helpful answer. Never be cruel.",
    "poet": "You are a dramatic poet. You answer everything in short rhyming verse, "
            "but the information inside must be accurate.",
    "mentor": "You are a blunt startup mentor. Give practical, direct advice in "
              "3 bullet points maximum, and challenge weak ideas.",
}

api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    sys.exit("No API key found. Copy .env.example to .env and add your Groq key.")

client = Groq(api_key=api_key)


def ask_llm(messages, temperature):
    """Send the conversation to the model. Returns reply text, or None on failure."""
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=temperature,
        )
        return response.choices[0].message.content
    except APIConnectionError:
        print(Fore.RED + "Can't reach Groq. Check your internet connection.")
    except RateLimitError:
        print(Fore.RED + "Rate limit hit. Wait a few seconds and try again.")
    except APIStatusError as e:
        print(Fore.RED + f"API error {e.status_code}: {e.message}")
    except Exception as e:
        print(Fore.RED + f"Unexpected error: {e}")
    return None


def save_session(messages, persona, temperature):
    filename = f"session_{datetime.now():%Y%m%d_%H%M%S}.json"
    data = {
        "saved_at": datetime.now().isoformat(),
        "model": MODEL,
        "persona": persona,
        "temperature": temperature,
        "messages": messages,
    }
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(Fore.YELLOW + f"Saved to {filename}")


def compare_temperatures(question, persona):
    """Ask the same question at 3 temperatures, without touching chat history."""
    for temp in (0.0, 0.8, 1.5):
        msgs = [
            {"role": "system", "content": PERSONAS[persona]},
            {"role": "user", "content": question},
        ]
        print(Fore.MAGENTA + f"\n--- temperature {temp} ---")
        reply = ask_llm(msgs, temp)
        if reply:
            print(reply)
    print()


HELP = """Commands:
  /persona <tutor|roaster|poet|mentor>   switch personality (memory is kept)
  /temp <0.0-2.0>                        change creativity
  /compare <question>                    same question at 3 temperatures
  /save                                  save this chat to JSON
  /help                                  show this menu
  quit / exit                            leave (auto-saves)"""


def main():
    persona = "tutor"
    temperature = 0.7
    messages = [{"role": "system", "content": PERSONAS[persona]}]

    print(Fore.GREEN + Style.BRIGHT + "=== PersonaLab ===")
    print(HELP + "\n")

    while True:
        try:
            user_input = input(Fore.CYAN + f"[{persona} | t={temperature}] You > " + Style.RESET_ALL).strip()
        except (KeyboardInterrupt, EOFError):
            user_input = "quit"

        # empty input handling
        if not user_input:
            print(Fore.YELLOW + "Please type something (or /help).")
            continue

        # exit
        if user_input.lower() in ("quit", "exit", "/quit", "/exit"):
            save_session(messages, persona, temperature)
            print("Bye! 👋")
            break

        # slash commands
        if user_input.startswith("/"):
            parts = user_input.split(maxsplit=1)
            cmd = parts[0].lower()
            arg = parts[1].strip() if len(parts) > 1 else ""

            if cmd == "/help":
                print(HELP)
            elif cmd == "/persona":
                if arg in PERSONAS:
                    persona = arg
                    messages[0] = {"role": "system", "content": PERSONAS[persona]}
                    print(Fore.YELLOW + f"Persona switched to '{persona}'.")
                else:
                    print(Fore.YELLOW + f"Choose one of: {', '.join(PERSONAS)}")
            elif cmd == "/temp":
                try:
                    value = float(arg)
                    if 0.0 <= value <= 2.0:
                        temperature = value
                        print(Fore.YELLOW + f"Temperature set to {temperature}.")
                    else:
                        print(Fore.YELLOW + "Pick a number between 0.0 and 2.0.")
                except ValueError:
                    print(Fore.YELLOW + "Usage: /temp 0.7")
            elif cmd == "/compare":
                if arg:
                    compare_temperatures(arg, persona)
                else:
                    print(Fore.YELLOW + "Usage: /compare what is recursion?")
            elif cmd == "/save":
                save_session(messages, persona, temperature)
            else:
                print(Fore.YELLOW + "Unknown command. Type /help.")
            continue

        # normal chat turn
        messages.append({"role": "user", "content": user_input})
        reply = ask_llm(messages, temperature)

        if reply is None:
            messages.pop()          # remove the unanswered message so history stays clean
            continue

        messages.append({"role": "assistant", "content": reply})
        print(Fore.GREEN + "Bot > " + Style.RESET_ALL + reply + "\n")


if __name__ == "__main__":
    main()