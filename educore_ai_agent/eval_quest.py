TEST_CASES = [
    {
        "id": 1,
        "question": "How many students are currently registered?",
        "expected_tool": "student_count_tool",
    },
    {
        "id": 2,
        "question": "Who teaches Maths?",
        "expected_tool": "search_teachers_tool",
    },
    {
        "id": 3,
        "question": "Find the student named Abdullah.",
        "expected_tool": "search_students_tool",
    },
    {
        "id": 4,
        "question": "Show me the Grade 6 classrooms.",
        "expected_tool": "search_classrooms_tool",
    },
    {
        "id": 5,
        "question": "How many students have unpaid fees?",
        "expected_tool": "school_analytics_tool",
    },
    {
        "id": 6,
        "question": "Give me the attendance breakdown.",
        "expected_tool": "school_analytics_tool",
    },
]