import pytest
from app.memory.short_term import memory_manager
from app.agent.graph import sql_agent_graph


@pytest.mark.asyncio
async def test_agent_graph_execution():
    session_id = "test_agent_flow"

    initial_state = {
        "session_id": session_id,
        "user_question": "Show Q2 sales",
        "retry_count": 0
    }

    final_state = await sql_agent_graph.ainvoke(initial_state)

    assert "final_answer" in final_state
    assert final_state.get("is_valid_sql") is True

    # Verify memory save node saved turn
    history = memory_manager.get_history(session_id)
    assert len(history) == 2
    assert history[0]["role"] == "user"
    assert history[0]["content"] == "Show Q2 sales"
    assert history[1]["role"] == "assistant"
