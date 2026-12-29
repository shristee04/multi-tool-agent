# Multi-Tool AI Agent

A beginner project: an AI agent that can use tools to answer questions.

## Features
- Calculator
- Web search
- Create, read and list files (terminal version only)
- Token meter, with estimated cost in the terminal

## Tech used
Python, Groq (openai/gpt-oss-120b), Streamlit, DDGS

## Live demo
Add your link here

## Run on your computer
1. Install the packages:

       pip install -r requirements.txt

2. Create a `.env` file:

       API_KEY=your_groq_key

3. Run the terminal version:

       python agent.py

4. Or run the web version:

       streamlit run stream.py

## Files
- `tools.py`: the tools and their descriptions
- `agent.py`: terminal agent
- `stream.py`: web app