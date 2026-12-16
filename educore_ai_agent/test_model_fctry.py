from langchain_google_genai import ChatGoogleGenerativeAI
from agent.model_fctry import build_agent

model = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    temperature=0,
)

agent = build_agent(model)

result = agent.invoke(
    {
        "messages": [
            {
                "role": "user",
                "content": "How many students are registered?"
            }
        ]
    },
    config={
        "configurable": {
            "thread_id": "gemini_test"
        }
    }
)

print("\nEduCore AI:", result["messages"][-1].content)