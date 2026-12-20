
# PromptForge Week 1 - LLM CLI Chatbot

## Project Overview

This project is a command-line AI chatbot
developed using Python and the Groq API.

It interacts with a Groq-hosted language model
and maintains conversation history to provide
context-aware responses.

## Features

- Real-time AI conversations
- Conversation memory
- Three different chatbot personalities
- Adjustable temperature parameter
- API error handling
- Empty input validation
- JSON conversation export
- Colored terminal output

## Technologies Used

- Python
- Groq API
- Llama language model
- python-dotenv
- Colorama
- JSON

## Project Structure

llm-cli-chatbot/
|
|-- chatbot.py
|-- .env.example
|-- .gitignore
|-- requirements.txt
|-- reflections.md
|-- sample_conversation.json
|-- README.md

## Installation

1. Clone this repository.

2. Create a virtual environment:

   python -m venv venv

3. Activate the environment.

4. Install dependencies:

   pip install -r requirements.txt

5. Create a .env file and add:

   GROQ_API_KEY=your_api_key_here

6. Run the chatbot:

   python chatbot.py

## Available Commands

- /persona 1 - Coding Tutor
- /persona 2 - Technical Assistant
- /persona 3 - Creative Companion
- /temp 0.2 - Change temperature
- quit - Exit chatbot

## Author

Riya Ghimiray

## Internship

PromptForge Virtual Internship
CodGen - Week 1
