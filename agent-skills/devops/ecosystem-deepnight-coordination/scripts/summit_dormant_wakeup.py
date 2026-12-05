def push_retirement_notice(agent: str):
    """Flag long-dormant agent for repair review."""
    msg = (
        f"No activity for 14+ days. Recommend review: "
        f"should this agent be repaired, merged, or replaced?"
    )
    msg_esc = msg.replace("'", "''")

    sql(
        f"INSERT INTO altair.knowledge_bridge "
        f"(from_agent, to_agent, category, title, detail, actionable, urgency) "
        f"VALUES ("
        f"'altair', 'meghan', 'repair_review', "
        f"'Needs review: {agent}', E'{msg_esc}', true, 'medium'"
        f");"
    )
