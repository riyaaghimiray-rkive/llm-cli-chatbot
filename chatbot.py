
import os
import json
from datetime import datetime

from dotenv import load_dotenv
from groq import Groq
from colorama import Fore, Style, init

# Initialize terminal colors
init(autoreset=True)

# Load environment variables
load_dotenv()

# Read API key
API_KEY = os.getenv("GROQ_API_KEY")

# Select a currently available Groq model
MODEL = "openai/gpt-oss-20b"

# Check API key
if not API_KEY:
    raise ValueError(
        "GROQ_API_KEY not found. Please check your .env file."
    )

# Connect to Groq
client = Groq(api_key=API_KEY)


# Three different chatbot personalities
PERSONAS = {
    "1": (
        "You are a patient coding tutor. "
        "Explain programming concepts in simple language "
        "with examples. Be friendly and encouraging."
    ),

    "2": (
        "You are a professional technical assistant. "
        "Give precise, structured and concise answers. "
        "Use technical terminology when appropriate."
    ),

    "3": (
        "You are a creative brainstorming companion. "
        "Suggest interesting ideas, think creatively "
        "and use engaging explanations."
    )
}


# Default settings
current_persona = "1"
temperature = 0.7

# Conversation history
messages = [
    {
        "role": "system",
        "content": PERSONAS[current_persona]
    }
]


# Function to save conversation
def save_conversation():

    filename = "sample_conversation.json"

    conversation_data = {
        "date": datetime.now().isoformat(),
        "model": MODEL,
        "temperature": temperature,
        "persona": current_persona,
        "messages": messages
    }

    try:
        with open(filename, "w", encoding="utf-8") as file:
            json.dump(
                conversation_data,
                file,
                indent=4,
                ensure_ascii=False
            )

        print(
            Fore.GREEN +
            f"\nConversation saved to {filename}"
        )

    except OSError as error:
        print(Fore.RED + f"Could not save conversation: {error}")


# Function to change personality
def change_persona(choice):

    global current_persona

    if choice not in PERSONAS:
        print(Fore.RED + "Invalid persona choice.")
        return

    current_persona = choice

    # Update system message
    messages[0]["content"] = PERSONAS[choice]

    print(Fore.GREEN + "Chatbot personality updated!")


# Function to change temperature
def change_temperature(value):

    global temperature

    try:
        new_temperature = float(value)

        if not 0 <= new_temperature <= 2:
            print(Fore.RED + "Temperature must be between 0 and 2.")
            return

        temperature = new_temperature

        print(
            Fore.GREEN +
            f"Temperature changed to {temperature}"
        )

    except ValueError:
        print(Fore.RED + "Please enter a valid number.")


# Function to communicate with the AI
def get_ai_response(user_input):

    messages.append({
        "role": "user",
        "content": user_input
    })

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=temperature
        )

        bot_reply = response.choices[0].message.content

        if not bot_reply:
            raise ValueError("The model returned an empty response.")

        messages.append({
            "role": "assistant",
            "content": bot_reply
        })

        return bot_reply

    except Exception as error:

        # Remove the unsuccessful user message
        messages.pop()

        print(
            Fore.RED +
            f"API Error: {error}"
        )

        return None


# Main chatbot function
def main():

    print(Fore.CYAN + "=" * 45)
    print(Fore.CYAN + "       PROMPTFORGE AI CHATBOT")
    print(Fore.CYAN + "=" * 45)

    print(Fore.YELLOW + "\nAvailable commands:")
    print(" /persona 1  - Coding Tutor")
    print(" /persona 2  - Technical Assistant")
    print(" /persona 3  - Creative Companion")
    print(" /temp 0.2   - Change temperature")
    print(" quit       - Exit chatbot")

    print(
        Fore.GREEN +
        "\nHello! I am your AI assistant."
    )

    while True:

        try:
            user_input = input(
                Fore.BLUE + "\nYou: " + Style.RESET_ALL
            ).strip()

            # Handle empty input
            if not user_input:
                print(Fore.RED + "Please enter a message.")
                continue

            # Exit command
            if user_input.lower() in ["quit", "exit"]:
                print(Fore.YELLOW + "Goodbye!")
                save_conversation()
                break

            # Change persona
            if user_input.startswith("/persona "):
                choice = user_input.split(maxsplit=1)[1]
                change_persona(choice)
                continue

            # Change temperature
            if user_input.startswith("/temp "):
                value = user_input.split(maxsplit=1)[1]
                change_temperature(value)
                continue

            # Get AI response
            bot_reply = get_ai_response(user_input)

            if bot_reply:
                print(
                    Fore.GREEN +
                    "\nBot: " +
                    bot_reply
                )

        except KeyboardInterrupt:
            print(Fore.YELLOW + "\nChatbot interrupted.")
            save_conversation()
            break


# Start program
if __name__ == "__main__":
    main()
