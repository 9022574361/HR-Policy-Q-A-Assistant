import os
import sqlite3

from rag_chain import (
    load_vector_store,
    get_llm,
    retrieve_context
)


# ============================================================
# DATABASE PATH
# ============================================================

DB_PATH = os.path.join(
    os.path.dirname(__file__),
    "..",
    "data",
    "employees.db"
)


# ============================================================
# SQL DATABASE TOOL
# ============================================================

def sql_query_tool(query):
    """
    Handles employee/database-related questions.
    """

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    query_lower = query.lower().strip()

    # ========================================================
    # 1. HIGHEST REMAINING LEAVES
    # ========================================================

    if (
        "highest" in query_lower
        and "remaining" in query_lower
    ) or (
        "maximum" in query_lower
        and "remaining" in query_lower
    ):

        cur.execute("""
            SELECT name, leaves_remaining
            FROM employees
            ORDER BY leaves_remaining DESC
            LIMIT 1
        """)

        row = cur.fetchone()
        conn.close()

        if not row:
            return "No employee data found."

        return (
            f"{row[0]} has the highest number of remaining leaves "
            f"with {row[1]} leaves remaining."
        )

    # ========================================================
    # 2. LOWEST REMAINING LEAVES
    # ========================================================

    if (
        "lowest" in query_lower
        and "remaining" in query_lower
    ) or (
        "minimum" in query_lower
        and "remaining" in query_lower
    ):

        cur.execute("""
            SELECT name, leaves_remaining
            FROM employees
            ORDER BY leaves_remaining ASC
            LIMIT 1
        """)

        row = cur.fetchone()
        conn.close()

        if not row:
            return "No employee data found."

        return (
            f"{row[0]} has the lowest number of remaining leaves "
            f"with {row[1]} leaves remaining."
        )

    # ========================================================
    # 3. MOST LEAVES TAKEN
    # ========================================================

    if (
        "most" in query_lower
        and "taken" in query_lower
    ) or (
        "highest" in query_lower
        and "taken" in query_lower
    ):

        cur.execute("""
            SELECT name, leaves_taken
            FROM employees
            ORDER BY leaves_taken DESC
            LIMIT 1
        """)

        row = cur.fetchone()
        conn.close()

        if not row:
            return "No employee data found."

        return (
            f"{row[0]} has taken the most leaves "
            f"with {row[1]} leaves taken."
        )

    # ========================================================
    # 4. LEAST LEAVES TAKEN
    # ========================================================

    if (
        "least" in query_lower
        and "taken" in query_lower
    ) or (
        "lowest" in query_lower
        and "taken" in query_lower
    ):

        cur.execute("""
            SELECT name, leaves_taken
            FROM employees
            ORDER BY leaves_taken ASC
            LIMIT 1
        """)

        row = cur.fetchone()
        conn.close()

        if not row:
            return "No employee data found."

        return (
            f"{row[0]} has taken the fewest leaves "
            f"with {row[1]} leaves taken."
        )

    # ========================================================
    # 5. TOTAL NUMBER OF EMPLOYEES
    # ========================================================

    if (
        "how many employees" in query_lower
        or "number of employees" in query_lower
        or "total employees" in query_lower
        or "employee count" in query_lower
    ):

        cur.execute("""
            SELECT COUNT(*)
            FROM employees
        """)

        count = cur.fetchone()[0]
        conn.close()

        return f"There are {count} employees in the database."

    # ========================================================
    # 6. LIST ALL EMPLOYEES
    # ========================================================

    if (
        "list employees" in query_lower
        or "all employees" in query_lower
        or "employees names" in query_lower
        or "employee names" in query_lower
    ):

        cur.execute("""
            SELECT name
            FROM employees
            ORDER BY name
        """)

        rows = cur.fetchall()
        conn.close()

        if not rows:
            return "No employees found."

        names = ", ".join(row[0] for row in rows)

        return f"The employees are: {names}."

    # ========================================================
    # 7. AVERAGE REMAINING LEAVES
    # ========================================================

    if (
        "average" in query_lower
        and "remaining" in query_lower
    ):

        cur.execute("""
            SELECT AVG(leaves_remaining)
            FROM employees
        """)

        average = cur.fetchone()[0]
        conn.close()

        if average is None:
            return "No employee data found."

        return (
            f"The average number of remaining leaves "
            f"is {average:.2f}."
        )

    # ========================================================
    # 8. AVERAGE LEAVES TAKEN
    # ========================================================

    if (
        "average" in query_lower
        and "taken" in query_lower
    ):

        cur.execute("""
            SELECT AVG(leaves_taken)
            FROM employees
        """)

        average = cur.fetchone()[0]
        conn.close()

        if average is None:
            return "No employee data found."

        return (
            f"The average number of leaves taken "
            f"is {average:.2f}."
        )

    # ========================================================
    # 9. EMPLOYEE NAME DETECTION
    # ========================================================

    known_names = [
        "Riya Sharma",
        "Arjun Mehta",
        "Kavya Nair",
        "Sameer Khan",
        "Priya Iyer"
    ]

    for employee_name in known_names:

        full_name = employee_name.lower()
        first_name = employee_name.split()[0].lower()

        if (
            full_name in query_lower
            or first_name in query_lower
        ):

            cur.execute("""
                SELECT
                    name,
                    department,
                    leaves_taken,
                    leaves_remaining,
                    join_date
                FROM employees
                WHERE name LIKE ?
            """, (f"%{employee_name}%",))

            row = cur.fetchone()
            conn.close()

            if not row:
                return (
                    f"No employee found matching "
                    f"'{employee_name}'."
                )

            name, department, taken, remaining, joined = row

            return (
                f"{name} works in {department}, "
                f"joined on {joined}, "
                f"has taken {taken} leaves, "
                f"and has {remaining} leaves remaining."
            )

    # ========================================================
    # 10. NO MATCH
    # ========================================================

    conn.close()

    return (
        "I could not find the requested employee "
        "or database information."
    )


# ============================================================
# QUERY ROUTER
# ============================================================

def route_query(query):
    """
    Decides whether the question should go to:
    
    SQL  -> employee/database questions
    RAG  -> company policy/document questions
    """

    query_lower = query.lower().strip()

    # ========================================================
    # POLICY / RAG QUESTIONS
    # ========================================================

    policy_keywords = [
        "policy",
        "work from home",
        "wfh",
        "remote work",
        "reimbursement",
        "company rules",
        "company rule",
        "hr policy",
        "holiday policy",
        "working hours",
        "attendance policy",
        "benefits",
        "expense policy"
    ]

    if any(
        keyword in query_lower
        for keyword in policy_keywords
    ):
        return "rag", query

    # ========================================================
    # DATABASE / SQL QUESTIONS
    # ========================================================

    sql_keywords = [
        "employee",
        "employees",
        "remaining leaves",
        "leaves remaining",
        "leaves taken",
        "taken leaves",
        "highest",
        "lowest",
        "maximum",
        "minimum",
        "most leaves",
        "least leaves",
        "average leaves",
        "employee count",
        "how many employees",
        "department",
        "joined",
        "join date"
    ]

    if any(
        keyword in query_lower
        for keyword in sql_keywords
    ):
        return "sql", query

    # ========================================================
    # DEFAULT = RAG
    # ========================================================

    return "rag", query


# ============================================================
# MAIN ANSWER FUNCTION
# ============================================================

def answer(query, llm, vs):

    tool, argument = route_query(query)

    # ========================================================
    # SQL AGENT
    # ========================================================

    if tool == "sql":

        tool_output = sql_query_tool(argument)

        prompt = f"""
You are an HR database assistant.

Answer the user's question using ONLY the database
information provided below.

DATABASE RESULT:
{tool_output}

USER QUESTION:
{query}

Instructions:
- Give a direct answer.
- Do not invent information.
- Do not add information that is not present.
- Keep the answer professional and concise.

ANSWER:
"""

    # ========================================================
    # RAG AGENT
    # ========================================================

    else:

        context, _ = retrieve_context(
            argument,
            vs,
            k=3
        )

        prompt = f"""
You are an HR Policy Assistant.

Answer the user's question using ONLY the provided
company policy context.

COMPANY POLICY CONTEXT:
{context}

USER QUESTION:
{query}

Instructions:
- Use only the provided context.
- Do not invent company policies.
- If the answer is not available in the context,
  say exactly:

"Not found in the company policy documents."

- Keep the answer clear and professional.

ANSWER:
"""

    # ========================================================
    # LLM RESPONSE
    # ========================================================

    response = llm.invoke(prompt)

    if hasattr(response, "content"):
        return response.content

    return str(response)


# ============================================================
# TERMINAL TESTING
# ============================================================

if __name__ == "__main__":

    print("Loading HR Assistant...")

    llm = get_llm()

    print("Loading vector store...")

    vs = load_vector_store()

    print()
    print("=" * 60)
    print("HR ASSISTANT READY")
    print("=" * 60)
    print("Type your question.")
    print("Type 'exit' or 'quit' to stop.")
    print("=" * 60)
    print()

    while True:

        query = input("You: ").strip()

        if query.lower() in ["exit", "quit"]:

            print("Goodbye!")
            break

        if not query:
            continue

        try:

            response = answer(
                query,
                llm,
                vs
            )

            print()
            print(f"Assistant: {response}")
            print()

        except Exception as e:

            print()
            print("ERROR:")
            print(e)
            print()