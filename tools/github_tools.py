import os
from dotenv import load_dotenv
from github import Github, Auth
from langchain_core.tools import tool

load_dotenv() 

token = os.getenv("GITHUB_TOKEN")
auth = Auth.Token(token)
g = Github(auth=auth)

@tool
def get_pr_info(repo_name: str, pr_number: int) -> str:
    """Gets the title, author, and description of a pull request."""
    repo = g.get_repo(repo_name)
    pr = repo.get_pull(pr_number)
    return f"Title: {pr.title}\nAuthor: {pr.user.login}\nBody: {pr.body}"

@tool
def get_pr_diff(repo_name: str, pr_number: int) -> str:
    """Gets the code changes (diff) of a pull request, showing what was added or removed."""
    repo = g.get_repo(repo_name)
    pr = repo.get_pull(pr_number)
    files = pr.get_files()
    
    diff = ""
    for f in files:
        diff += f"\n### {f.filename}\nStatus: {f.status}\nChanges: +{f.additions} -{f.deletions}\n"
        if f.patch:
            diff += f.patch
    return diff

@tool
def get_review_comments(repo_name: str, pr_number: int) -> str:
    """Gets all review comments on a PR and whether their threads are resolved."""
    repo = g.get_repo(repo_name)
    pr = repo.get_pull(pr_number)
    
    comments = []
    for comment in pr.get_review_comments():
        comments.append({
            "id": comment.id,
            "file": comment.path,
            "line": comment.position,
            "body": comment.body,
            "author": comment.user.login
        })
    
    if not comments:
        return "No review comments found on this PR."
    
    result = f"Found {len(comments)} review comment(s):\n"
    for c in comments:
        result += f"\n- [{c['id']}] {c['file']} line {c['line']}: {c['body']} (by {c['author']})"
    return result

@tool
def post_review_comment(repo_name: str, pr_number: int, 
                         filename: str, line: int, comment: str) -> str:
    """Posts an inline review comment on a specific line of a file in a PR."""
    repo = g.get_repo(repo_name)
    pr = repo.get_pull(pr_number)
    commit = list(pr.get_commits())[-1]  # latest commit
    
    pr.create_review_comment(
        body=comment,
        commit=commit,
        path=filename,
        line=line
    )
    return f"Comment posted on {filename} line {line}."

@tool
def submit_review(repo_name: str, pr_number: int, 
                   verdict: str, summary: str) -> str:
    """
    Submits the final review on a PR.
    verdict must be one of: APPROVE, REQUEST_CHANGES, COMMENT
    summary is the overall review message shown to the author.
    """
    valid = ["APPROVE", "REQUEST_CHANGES", "COMMENT"]
    if verdict not in valid:
        return f"Invalid verdict '{verdict}'. Must be one of {valid}"
    
    repo = g.get_repo(repo_name)
    pr = repo.get_pull(pr_number)
    pr.create_review(body=summary, event=verdict)
    return f"Review submitted: {verdict}"

@tool
def check_existing_reviews(repo_name: str, pr_number: int, reviewer_username: str) -> str:
    """Check if a specific user has already reviewed this PR."""
    repo = g.get_repo(repo_name)
    pr = repo.get_pull(pr_number)
    reviews = pr.get_reviews()
    
    for review in reviews:
        if review.user.login == reviewer_username:
            return f"Found existing review by {reviewer_username}"
    return f"No review found by {reviewer_username}"