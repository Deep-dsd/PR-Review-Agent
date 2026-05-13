from dotenv import load_dotenv
load_dotenv()

from tools.github_tools import get_pr_info, get_pr_diff, get_review_comments

# Test 1 — PR info
print("=== PR INFO ===")
print(get_pr_info.invoke({"repo_name": "Deep-dsd/Agent-Review", "pr_number": 1}))

# Test 2 — Diff
print("\n=== PR DIFF ===")
print(get_pr_diff.invoke({"repo_name": "Deep-dsd/Agent-Review", "pr_number": 1}))

# Test 3 — Comments
print("\n=== REVIEW COMMENTS ===")
print(get_review_comments.invoke({"repo_name": "Deep-dsd/Agent-Review", "pr_number": 1}))