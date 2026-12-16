from typing import TypedDict

from dotenv import load_dotenv

load_dotenv()

from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, START, END


# 1. Define the state
class AgentState(TypedDict):
    question: str
    answer: str


# 2. Initialize Gemini
llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",

)


# 3. Create a node
def ask_gemini(state: AgentState):
    """give the output clean in a structured form like JSON """
    response = llm.invoke(state["question"])

    return {
        "answer": response.content
    }


# 4. Create the graph
graph_builder = StateGraph(AgentState)

graph_builder.add_node("ask_gemini", ask_gemini)

graph_builder.add_edge(START, "ask_gemini")
graph_builder.add_edge("ask_gemini", END)


# 5. Compile the graph
graph = graph_builder.compile()


# 6. Run the graph
result = graph.invoke({
    "question": "What is an AI school administrator assistant?",
    "answer": ""
})

print("Question:", result["question"])
print("Answer:", result["answer"])