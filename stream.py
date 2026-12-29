import json
import os
from dotenv import load_dotenv
import streamlit as st
from openai import OpenAI, OpenAIError
from tools import tool_list, functions

load_dotenv()
api_key= os.getenv("API_KEY") or st.secrets["API_KEY"]
client= OpenAI(api_key=api_key, base_url="https://api.groq.com/openai/v1")

allowed= ["calculator", "web_search"]
web_tools= []
for tool in tool_list:
    if tool["function"]["name"] in allowed:
        web_tools.append(tool)

st.title("My AI Agent")

if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "system", "content": "You are a helpful agent. Keep answers short. You cannot create or read files here, so say that if asked."}]
    st.session_state.tokens = 0

messages= st.session_state.messages

for message in messages:
    if message ['role'] in ['user', 'assistant'] and message['content']:
        st.chat_message(message['role']).write(message["content"])

question= st.chat_input("Ask something")

if question:
    st.chat_message('user').write(question)
    messages.append({"role": "user", "content": question})

    
    for step in range(6):
        try:
            response=  client.chat.completions.create(
                model="openai/gpt-oss-120b",
                messages= messages,
                tools=web_tools
            )
        except OpenAIError as error:
            st.error(f"something went wrong: {error}")
            break
        st.session_state.tokens += response.usage.total_tokens
        answer= response.choices[0].message
        saved_answer= {"role": "assistant", "content": answer.content or ""}
        messages.append(saved_answer)

        if not answer.tool_calls:
            st.chat_message("assistant").write(answer.content)
            break

        saved_answer['tool_calls']= []
        for call in answer.tool_calls:
            saved_answer["tool_calls"].append(call.model_dump())

        for call in answer.tool_calls:
            name= call.function.name

            try: 
                if name not in allowed:
                    raise ValueError(f"tool not allowedd")
                result= functions[name](**json.loads(call.function.arguments))

            except Exception as error:
                result= f"error {error}"

            messages.append({"role":"tool", "tool_call_id": call.id, "content": result[:3000]})

st.caption(f" Total token used: {st.session_state.tokens}")