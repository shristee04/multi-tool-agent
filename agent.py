import json
import os
from dotenv import load_dotenv
from openai import OpenAI
from tools import functions, tool_list

load_dotenv()
client= OpenAI(
    api_key=os.getenv("API_KEY"),
    base_url="https://api.groq.com/openai/v1")

messages = [
    {"role": "system", "content": "Answer in plain text. Do not use LaTeX or Markdown."}
]
input_tokens = 0
output_tokens = 0


while True:
    question= input("\nYou: ")
    if question == "exit":
        break
    messages.append({"role": "user", "content": question })

    for step in range(6):
        response= client.chat.completions.create(
            model= "openai/gpt-oss-120b",
            messages= messages,
            tools= tool_list
        )

        input_tokens += response.usage.prompt_tokens
        output_tokens += response.usage.completion_tokens

        answer= response.choices[0].message
        saved_answer= {"role": "assistant", "content": answer.content or ""}
        messages.append(saved_answer)

        if not answer.tool_calls:
            print("Agent:", answer.content)
            break

        saved_answer["tool_calls"]= []
        for call in answer.tool_calls:
            saved_answer["tool_calls"].append(call.model_dump())

        for call in answer.tool_calls:
            name = call.function.name
            print("usage tool:", name)

            try:
                inputs= json.loads(call.function.arguments)
                results= functions[name](**inputs)

            except Exception as error:
                results= f"error: {error}"

            messages.append(
                {
                "role": "tool",
                "tool_call_id": call.id,
                "content": results[:3000],
                }
        )

    cost = (input_tokens * 0.15 + output_tokens * 0.60) / 1_000_000
    print(f"Tokens in={input_tokens} out={output_tokens} cost=${cost:.5f}")

