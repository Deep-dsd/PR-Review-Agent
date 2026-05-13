import os
import logging
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode
from state import PRReviewState
from tools.github_tools import (
    get_pr_info, get_pr_diff,
    get_review_comments, post_review_comment, submit_review
)
from github import Github, Auth

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# -- LLM + Tools --
tools = [get_pr_info, get_pr_diff, get_review_comments, 
         post_review_comment, submit_review]
llm = ChatGroq(model="llama-3.3-70b-versatile")
llm_with_tools = llm.bind_tools(tools)

SYSTEM_PROMPT = """You are an expert code reviewer bot. You have access to GitHub tools.

For INITIAL REVIEW:
1. Fetch PR info and diff
2. Analyze the code for bugs, security issues, code quality, missing edge cases
3. Post inline comments on specific lines for each issue found
4. Submit a final review with REQUEST_CHANGES if issues found, APPROVE if code looks good
5. Be specific — always reference filenames and line numbers
6. After submitting the review with submit_review, STOP and respond with "Review complete."

For RE-REVIEW:
1. Fetch existing review comments
2. Fetch the latest diff
3. If all previous issues look addressed — submit APPROVE
4. If issues remain — post new comments and REQUEST_CHANGES again
5. After submitting the review, STOP and respond with "Review complete."

Always be concise and actionable. Do not call tools after submitting the final review."""

# -- Nodes --
def llm_node(state: PRReviewState):
    response = llm_with_tools.invoke(state["messages"])
    return {"messages": [response]}

tool_node = ToolNode(tools)

def should_continue(state: PRReviewState):
    last_message = state["messages"][-1]
    if last_message.tool_calls:
        return "tools"
    return END

# -- Build the graph --
graph = StateGraph(PRReviewState)

graph.add_node("llm", llm_node)
graph.add_node("tools", tool_node)

graph.add_edge(START, "llm")
graph.add_conditional_edges("llm", should_continue)
graph.add_edge("tools", "llm")

agent = graph.compile()


def has_prior_review(repo_name: str, pr_number: int) -> bool:
    """Check if the bot has already submitted a review on this PR."""
    token = os.getenv("GITHUB_TOKEN")
    bot_username = os.getenv("BOT_USERNAME")
    
    if not token or not bot_username:
        return False
    
    try:
        auth = Auth.Token(token)
        g = Github(auth=auth)
        repo = g.get_repo(repo_name)
        pr = repo.get_pull(pr_number)
        reviews = pr.get_reviews()
        
        for review in reviews:
            if review.user.login == bot_username:
                return True
        return False
    except Exception as e:
        print(f"Error checking prior reviews: {e}")
        return False


def run_initial_review(repo_name: str, pr_number: int):
    logger.info(f"Starting initial review of PR #{pr_number} in {repo_name}")
    print(f"\n🔍 Starting initial review of PR #{pr_number} in {repo_name}...\n")
    
    try:
        result = agent.invoke(
        {
            "messages": [
                SystemMessage(content=SYSTEM_PROMPT),
                HumanMessage(content=f"Do an initial review of PR #{pr_number} in {repo_name}. "
                                      f"Post inline comments for any issues and submit your verdict. "
                                      f"After submitting the review, respond with 'Review complete.'")
            ],
            "repo_name": repo_name,
            "pr_number": pr_number,
            "phase": "initial_review",
            "verdict": "",
            "issues_found": [],
            "unresolved_comments": 0
        },
            {"recursion_limit": 25}  # allow more iterations for complex reviews
        )
        
        logger.info(f"Initial review completed for PR #{pr_number}")
        print("\n--- ALL MESSAGES ---")
        for msg in result["messages"]:
            print(f"\n[{msg.__class__.__name__}]")
            print(f"Content: {msg.content}")
            # if it's an AI message show tool calls too
            if hasattr(msg, "tool_calls") and msg.tool_calls:
                print(f"Tool calls: {msg.tool_calls}")
        
        return result
    except Exception as e:
        logger.error(f"Error during initial review: {e}", exc_info=True)
        raise


def run_re_review(repo_name: str, pr_number: int):
    """Re-reviews a PR after author has addressed comments"""
    logger.info(f"Starting re-review of PR #{pr_number} in {repo_name}")
    print(f"\n🔄 Re-reviewing PR #{pr_number} in {repo_name}...\n")
    
    try:
        result = agent.invoke({
        "messages": [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=f"Re-review PR #{pr_number} in {repo_name}. "
                                  f"Check if previous comments are addressed. "
                                  f"Approve if everything looks good, otherwise request more changes. "
                                  f"After submitting the review, respond with 'Review complete.'")
        ],
        "repo_name": repo_name,
        "pr_number": pr_number,
        "phase": "re_review",
        "verdict": "",
        "issues_found": [],
        "unresolved_comments": 0
        }, {"recursion_limit": 25})
        
        logger.info(f"Re-review completed for PR #{pr_number}")
        print("✅ Re-review complete!")
        print("\n--- Final Decision ---")
        print(result["messages"][-1].content)
        
        return result
    except Exception as e:
        logger.error(f"Error during re-review: {e}", exc_info=True)
        raise


# -- Entry point --
if __name__ == "__main__":
    import sys
    
    repo = "Deep-dsd/Agent-Review"
    pr = 1
    
    # Pass "re-review" as argument to trigger re-review
    # Otherwise does initial review
    if len(sys.argv) > 1 and sys.argv[1] == "re-review":
        run_re_review(repo, pr)
    else:
        run_initial_review(repo, pr)