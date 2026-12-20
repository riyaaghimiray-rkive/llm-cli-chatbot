
import os
from dotenv import load_dotenv
from groq import Groq

# Load the API key from .env
load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("API key not found! Check your .env file.")

# Connect to Groq
client = Groq(api_key=api_key)

# Choose a model currently available in your Groq account
MODEL = "openai/gpt-oss-20b"
# Send a test message to the model
response = client.chat.completions.create(
    model=MODEL,
    messages=[
        {"role": "user", "content": "Hello"}
    ],
    temperature=0.7
)

# Print the AI response
print("AI:", response.choices[0].message.content)