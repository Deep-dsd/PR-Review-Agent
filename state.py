from typing import TypedDict, Annotated
from langgraph.graph.message import add_messages

class PRReviewState(TypedDict):
    # Message history — same as MessagesState but now part of our custom state
    messages: Annotated[list, add_messages]
    
    # PR context
    repo_name: str
    pr_number: int
    
    # Review tracking
    phase: str          # "initial_review" or "re_review"
    verdict: str        # "APPROVE", "REQUEST_CHANGES", "COMMENT", or ""
    issues_found: list  # list of issues the agent identified
    unresolved_comments: int  # count of unresolved comments