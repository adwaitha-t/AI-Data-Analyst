
from typing import TypedDict, Any

from langgraph.graph import StateGraph, END

from tools.ai_engine import (
    generate_sql,
    generate_insights,
    repair_sql
)

from tools.sql_engine import execute_sql


class AgentState(TypedDict):
    question: str
    df: Any
    sql_query: str
    result: Any
    insights: str
    error: str
    attempts: int


# Generate initial SQL
def generate_sql_node(state: AgentState):

    try:
        sql = generate_sql(
            state["question"],
            state["df"]
        )

        return {
            "sql_query": sql,
            "error": ""
        }

    except Exception as e:
        return {"error": str(e)}


# Execute SQL
def execute_sql_node(state: AgentState):

    attempts = state["attempts"] + 1

    try:
        result = execute_sql(
            state["df"],
            state["sql_query"]
        )

        return {
            "result": result,
            "error": "",
            "attempts": attempts
        }

    except Exception as e:
        return {
            "error": str(e),
            "attempts": attempts
        }


# Correct failed SQL
def repair_sql_node(state: AgentState):

    try:
        corrected_sql = repair_sql(
            state["question"],
            state["df"],
            state["sql_query"],
            state["error"]
        )

        return {
            "sql_query": corrected_sql,
            "error": ""
        }

    except Exception as e:
        return {"error": str(e)}


# Generate insights
def insights_node(state: AgentState):

    insights = generate_insights(
        state["question"],
        state["result"]
    )

    return {"insights": insights}


# Routing after SQL generation
def after_generation(state: AgentState):

    if state["error"]:
        return "failed"

    return "execute"


# Routing after SQL execution
def after_execution(state: AgentState):

    if not state["error"]:
        return "success"

    if state["attempts"] < 3:
        return "repair"

    return "failed"


# Routing after SQL correction
def after_repair(state: AgentState):

    if state["error"]:
        return "failed"

    return "execute"


# Build graph
workflow = StateGraph(AgentState)

workflow.add_node("generate_sql", generate_sql_node)
workflow.add_node("execute_sql", execute_sql_node)
workflow.add_node("repair_sql", repair_sql_node)
workflow.add_node("generate_insights", insights_node)

workflow.set_entry_point("generate_sql")

workflow.add_conditional_edges(
    "generate_sql",
    after_generation,
    {
        "execute": "execute_sql",
        "failed": END
    }
)

workflow.add_conditional_edges(
    "execute_sql",
    after_execution,
    {
        "success": "generate_insights",
        "repair": "repair_sql",
        "failed": END
    }
)

workflow.add_conditional_edges(
    "repair_sql",
    after_repair,
    {
        "execute": "execute_sql",
        "failed": END
    }
)

workflow.add_edge("generate_insights", END)

agent = workflow.compile()


def run_agent(question, df):

    initial_state = {
        "question": question,
        "df": df,
        "sql_query": "",
        "result": None,
        "insights": "",
        "error": "",
        "attempts": 0
    }

    return agent.invoke(initial_state)
