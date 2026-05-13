#!/usr/bin/env python3
"""
Manual testing script for PR Review Agent.
Use this to test the agent on a specific PR without webhooks.

Usage:
    python manual_test.py <repo> <pr_number> [--re-review]

Example:
    python manual_test.py Deep-dsd/Agent-Review 1
    python manual_test.py Deep-dsd/Agent-Review 1 --re-review
"""

import sys
import argparse
from dotenv import load_dotenv
from main import run_initial_review, run_re_review, has_prior_review

load_dotenv()

def main():
    parser = argparse.ArgumentParser(
        description="Manually trigger PR review for testing",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python manual_test.py owner/repo 123
  python manual_test.py owner/repo 123 --re-review
  python manual_test.py owner/repo 123 --auto
        """
    )
    parser.add_argument("repo", help="Repository name (e.g., owner/repo)")
    parser.add_argument("pr_number", type=int, help="PR number to review")
    parser.add_argument(
        "--re-review",
        action="store_true",
        help="Force re-review mode"
    )
    parser.add_argument(
        "--auto",
        action="store_true",
        help="Automatically detect if this is a re-review"
    )
    
    args = parser.parse_args()
    
    repo = args.repo
    pr_num = args.pr_number
    
    print(f"Repository: {repo}")
    print(f"PR Number: {pr_num}")
    print("-" * 60)
    
    # Determine review mode
    if args.auto:
        is_re_review = has_prior_review(repo, pr_num)
        mode = "re-review" if is_re_review else "initial review"
        print(f"Auto-detected mode: {mode}")
    elif args.re_review:
        is_re_review = True
        print("Mode: re-review (forced)")
    else:
        is_re_review = False
        print("Mode: initial review")
    
    print("-" * 60)
    
    # Run the review
    try:
        if is_re_review:
            run_re_review(repo, pr_num)
        else:
            run_initial_review(repo, pr_num)
        
        print("-" * 60)
        print("✅ Review completed successfully!")
    except Exception as e:
        print("-" * 60)
        print(f"❌ Error during review: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
