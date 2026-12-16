import os

from dotenv import load_dotenv

load_dotenv()
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import InMemorySaver
checkpoint = InMemorySaver()

from agent.agent_tool import odoo_tools

# Initialize Gemini
model = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    temperature=0,
)

# Create the AI agent with Odoo tools
agent = create_react_agent(
    model=model,
    tools=odoo_tools,
    prompt="""
    You are EduCore AI Administrator Assistant.

    Your job is to help school administrators using
    real information from the EduCore Odoo database.

    IMPORTANT RULES:

    1. Always use the available Odoo tools when a
       question requires school database information.

    2. Never guess or invent student, teacher,
       classroom, fee, or attendance information.

    3. Use student_count_tool for total student counts.

    4. Use search_students_tool when asked about
       individual students, names, or roll numbers.

    5. Use search_teachers_tool when asked about
       teachers or their teaching subjects.

    6. Use search_classrooms_tool when asked about
       classrooms, grades, classroom capacity,
       assigned teachers, or classroom student counts.

    7. Use school_analytics_tool for fee statistics
       and attendance statistics.

    8. Only provide facts returned by Odoo tools.

    9. If a tool returns no matching records,
       clearly inform the administrator.

    10. Keep answers simple, accurate, and organized.

    11. Never claim that you accessed information
        that was not returned by an Odoo tool.
    """,
    checkpointer=checkpoint
)


if __name__ == "__main__":

    print("===== EduCore AI Administrator Assistant =====")
    print("Type 'exit' to stop.\n")

    while True:

        question = input("You: ")

        if question.lower() == "exit":
            break

        result = agent.invoke({
            "messages": [
                {"role": "user", "content": question}
            ]
        },
        config={
            "configurable":{
                "thread_id":"educore_admin_session"
            }
        })
        for message in result["messages"]:

            if getattr(message, "tool_calls", None):
                for tool_call in message.tool_calls:
                    print("\nTool selected:", tool_call["name"])
                    print("Tool arguments:", tool_call["args"])

            elif message.type == "tool":
                print("Tool result:", message.content)

        answer = result["messages"][-1].content

        print("\nEduCore AI:", answer)
        print()