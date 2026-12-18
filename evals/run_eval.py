from agent.main import create_agent
from evals.questions import questions

passed = 0

for index, item in enumerate(questions, start=1):

    agent = create_agent()

    response = agent.invoke({
        "messages": [
            {
                "role": "user",
                "content": item["question"]
            }
        ]
    })

    answer = str(response["messages"][-1].content)

    missing = [
        expected
        for expected in item["expected"]
        if expected.lower() not in answer.lower()
    ]

    if not missing:
        passed += 1
        status = "PASS"
    else:
        status = "FAIL"

    print(f"\nQuestion {index}: {status}")
    print(item["question"])

    if missing:
        print("Missing:", missing)

percentage = (passed / len(questions)) * 100

print("\n========== EVALUATION RESULTS ==========")
print(f"Passed: {passed}/{len(questions)}")
print(f"Score: {percentage:.2f}%")