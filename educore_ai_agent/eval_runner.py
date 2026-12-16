
import time
import csv

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_openai import ChatOpenAI

from agent.model_fctry import build_agent
from eval_quest import TEST_CASES

# 1. Initialize models

models = {
    "Gemini": ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        temperature=0,
    ),

    "GPT-4o": ChatOpenAI(
        model="gpt-4o",
        temperature=0,
    ),
}

# 2. Expected database evidence for each test
# Based on the current EduCore test database.

EXPECTED_EVIDENCE = {
    1: ["15"],
    2: ["Ahmed", "Maths"],
    3: ["Abdullah", "Roll Number: 7"],
    4: ["Grade 5-A", "Grade 6-A"],
    5: ["Fees unpaid: 3"],
    6: ["Present: 12", "Absent: 2", "Late: 1"],
}

# 3. Run one question through an agent

def evaluate_question(agent, question, thread_id):

    start_time = time.perf_counter()

    result = agent.invoke(
        {"messages": [{"role": "user", "content": question}]},
        config={
            "configurable": {
                "thread_id": thread_id
            }
        }
    )

    end_time = time.perf_counter()

    selected_tools = []
    tool_outputs = []

    for message in result["messages"]:

        if getattr(message, "tool_calls", None):
            for tool_call in message.tool_calls:
                selected_tools.append(tool_call["name"])

        if message.type == "tool":
            content = message.content

            if isinstance(content, list):
                content = " ".join(
                    block.get("text", "")
                    for block in content
                    if isinstance(block, dict)
                )

            tool_outputs.append(str(content))

    answer = result["messages"][-1].content

    if isinstance(answer, list):
        answer = " ".join(
            block.get("text", "")
            for block in answer
            if isinstance(block, dict)
        )

    return {
        "answer": str(answer),
        "tools": selected_tools,
        "tool_outputs": "\n".join(tool_outputs),
        "response_time": round(end_time - start_time, 2),
    }

# 4. Evaluate all models

results = []

for model_name, model in models.items():

    print(f"\n========== Testing {model_name} ==========")

    agent = build_agent(model)

    for test in TEST_CASES:

        print(f"\nQuestion {test['id']}: {test['question']}")

        try:

            output = evaluate_question(
                agent,
                test["question"],
                f"{model_name}_question_{test['id']}"
            )

            selected_tools = output["tools"]
            tool_outputs = output["tool_outputs"]

            # Check expected tool selection
            tool_correct = (
                test["expected_tool"] in selected_tools
            )

            # Check actual database evidence
            expected_values = EXPECTED_EVIDENCE[test["id"]]

            evidence_correct = all(
                value.lower() in tool_outputs.lower()
                for value in expected_values
            )

            status = "Success"

            print("Selected tools:", selected_tools)
            print("Tool selection correct:", tool_correct)
            print("Database evidence correct:", evidence_correct)
            print("Answer:", output["answer"])
            print("Response time:", output["response_time"], "seconds")

            results.append({
                "model": model_name,
                "question_id": test["id"],
                "question": test["question"],
                "expected_tool": test["expected_tool"],
                "selected_tools": ", ".join(selected_tools),
                "tool_selection_correct": tool_correct,
                "tool_outputs": tool_outputs,
                "answer": output["answer"],
                "database_evidence_correct": evidence_correct,
                "response_time_seconds": output["response_time"],
                "status": status,
            })

        except Exception as error:

            print("Error:", str(error))

            results.append({
                "model": model_name,
                "question_id": test["id"],
                "question": test["question"],
                "expected_tool": test["expected_tool"],
                "selected_tools": "",
                "tool_selection_correct": False,
                "tool_outputs": "",
                "answer": str(error),
                "database_evidence_correct": False,
                "response_time_seconds": "",
                "status": "Failed",
            })

# 5. Save results to CSV

with open(
    "evaluation_results.csv",
    "w",
    newline="",
    encoding="utf-8"
) as file:

    fieldnames = [
        "model",
        "question_id",
        "question",
        "expected_tool",
        "selected_tools",
        "tool_selection_correct",
        "tool_outputs",
        "answer",
        "database_evidence_correct",
        "response_time_seconds",
        "status",
    ]

    writer = csv.DictWriter(file, fieldnames=fieldnames)

    writer.writeheader()
    writer.writerows(results)

# 6. Evaluation summary

print("\n========== EVALUATION SUMMARY ==========")

for model_name in models.keys():

    model_results = [
        result for result in results
        if result["model"] == model_name
    ]

    total = len(model_results)

    successful = sum(
        1 for result in model_results
        if result["status"] == "Success"
    )

    correct_tools = sum(
        1 for result in model_results
        if result["tool_selection_correct"]
    )

    correct_evidence = sum(
        1 for result in model_results
        if result["database_evidence_correct"]
    )

    times = [
        float(result["response_time_seconds"])
        for result in model_results
        if result["response_time_seconds"] != ""
    ]

    average_time = sum(times) / len(times) if times else 0

    print(f"\nModel: {model_name}")
    print(f"Total questions: {total}")
    print(f"Successful executions: {successful}/{total}")
    print(f"Correct tool selections: {correct_tools}/{total}")
    print(f"Correct database evidence: {correct_evidence}/{total}")
    print(f"Average response time: {average_time:.2f} seconds")

print("\n====================================")
print("EVALUATION COMPLETED")
print("Results saved in evaluation_results.csv")
print("====================================")