from dotenv import load_dotenv

load_dotenv()
from langchain_openai import ChatOpenAI

from agent.model_fctry import build_agent

# Initialize OpenAI
model = ChatOpenAI(
    model="gpt-4o"
)

# Build EduCore agent using OpenAI
agent = build_agent(model)

print("Testing OpenAI with EduCore...")

result = agent.invoke(
    {
        "messages": [
            {
                "role": "user",
                "content": "How many students are currently registered?"
            }
        ]
    },
    config={
        "configurable": {
            "thread_id": "openai_test"
        }
    }
)

for message in result["messages"]:
    if getattr(message, "tool_calls", None):
        for tool_call in message.tool_calls:
            print("Tool selected:", tool_call["name"])

print("\nEduCore AI:", result["messages"][-1].content)