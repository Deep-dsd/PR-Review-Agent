# Testing Guide

Comprehensive testing checklist for the PR Review Agent before deploying to production.

## Pre-Testing Setup

- [ ] Virtual environment activated
- [ ] All dependencies installed
- [ ] `.env` file configured with valid credentials
- [ ] `python test_setup.py` passes all checks

## Unit Testing

### 1. GitHub API Connection

```bash
python -c "from github import Github, Auth; import os; from dotenv import load_dotenv; load_dotenv(); g = Github(auth=Auth.Token(os.getenv('GITHUB_TOKEN'))); print(f'Connected as: {g.get_user().login}')"
```

Expected: Should print your bot's username

### 2. Groq API Connection

```bash
python -c "from langchain_groq import ChatGroq; from dotenv import load_dotenv; load_dotenv(); llm = ChatGroq(model='llama-3.3-70b-versatile'); print(llm.invoke('test').content)"
```

Expected: Should return a response from the LLM

### 3. GitHub Tools

```bash
python test_tools.py
```

Expected: Should successfully fetch PR info and diff

### 4. Has Prior Review Function

Test the `has_prior_review()` helper:

```python
python -c "from main import has_prior_review; print(has_prior_review('owner/repo', 1))"
```

Expected: Returns `True` or `False` without errors

## Integration Testing

### 5. Manual Review Test

Test the full agent workflow without webhooks:

```bash
# Create a test PR first in your repo, then:
python manual_test.py owner/repo <PR_NUMBER>
```

Checklist:
- [ ] Agent starts without errors
- [ ] Fetches PR info successfully
- [ ] Fetches PR diff successfully
- [ ] Analyzes the code
- [ ] Posts inline comments (check on GitHub)
- [ ] Submits final review (APPROVE or REQUEST_CHANGES)
- [ ] Completes within recursion limit

### 6. Re-review Test

After the initial review, make changes and test re-review:

```bash
# Make some changes to the PR, then:
python manual_test.py owner/repo <PR_NUMBER> --re-review
```

Checklist:
- [ ] Agent detects it's a re-review
- [ ] Fetches previous comments
- [ ] Checks if issues are addressed
- [ ] Posts new comments if needed
- [ ] Updates final review status

### 7. Auto-Detection Test

Test automatic detection of review phase:

```bash
# On a PR that hasn't been reviewed:
python manual_test.py owner/repo <NEW_PR> --auto

# On a PR that has been reviewed:
python manual_test.py owner/repo <REVIEWED_PR> --auto
```

Checklist:
- [ ] Correctly identifies new PRs as initial review
- [ ] Correctly identifies reviewed PRs as re-review

## Webhook Testing

### 8. Local Webhook Server

Start the server:

```bash
python webhook_server.py
```

Test endpoints:

```bash
# Health check
curl http://localhost:5000/health

# Root endpoint
curl http://localhost:5000/

# Webhook endpoint (should require valid signature)
curl -X POST http://localhost:5000/webhook
```

Expected responses:
- `/health`: `{"status": "healthy"}`
- `/`: JSON with bot info
- `/webhook`: `{"error": "Invalid signature"}` (401)

### 9. Webhook Signature Verification

Test signature verification:

```python
python -c "
import hmac
import hashlib
import os
from dotenv import load_dotenv
load_dotenv()

secret = os.getenv('WEBHOOK_SECRET')
payload = b'test payload'
signature = 'sha256=' + hmac.new(secret.encode(), payload, hashlib.sha256).hexdigest()
print(f'Signature: {signature}')
"
```

### 10. ngrok Testing

Terminal 1:
```bash
python webhook_server.py
```

Terminal 2:
```bash
ngrok http 5000
```

Configure GitHub webhook with ngrok URL and test:
- [ ] Create a PR
- [ ] Assign bot to PR
- [ ] Check webhook delivery in GitHub (should be 200 OK)
- [ ] Check server logs for processing
- [ ] Verify review appears on GitHub

## Edge Case Testing

### 11. Invalid PR Number

```bash
python manual_test.py owner/repo 99999
```

Expected: Should handle gracefully with error message

### 12. Non-existent Repository

```bash
python manual_test.py nonexistent/repo 1
```

Expected: Should handle gracefully with error message

### 13. PR with No Changes

Test on a PR with empty diff:

Expected: Agent should handle gracefully

### 14. Very Large PR

Test on a PR with many files (100+ lines changed):

Checklist:
- [ ] Agent doesn't timeout
- [ ] Reviews within recursion limit
- [ ] Posts relevant comments
- [ ] Completes successfully

### 15. PR with Merge Conflicts

Test on a PR with merge conflicts:

Expected: Agent should still be able to review the changes

### 16. Multiple Rapid Assignments

Rapidly assign and unassign bot multiple times:

Checklist:
- [ ] Server handles multiple webhooks
- [ ] No race conditions
- [ ] Each review completes independently

## Error Handling Testing

### 17. Invalid GitHub Token

Temporarily set invalid token in `.env`:

```bash
GITHUB_TOKEN=ghp_invalid
python manual_test.py owner/repo 1
```

Expected: Clear error message about authentication

### 18. Invalid Groq API Key

Temporarily set invalid Groq key:

```bash
GROQ_API_KEY=invalid
python manual_test.py owner/repo 1
```

Expected: Clear error message about API key

### 19. Rate Limiting

Make many rapid requests to test rate limiting:

Expected: Graceful handling of rate limit errors

### 20. Network Timeout

Test with poor network connection:

Expected: Appropriate timeout and error messages

## Performance Testing

### 21. Review Speed

Time a typical review:

```bash
time python manual_test.py owner/repo <PR_NUMBER>
```

Target: Complete within 2-3 minutes for typical PR

### 22. Memory Usage

Monitor memory during review:

```bash
# In one terminal
python webhook_server.py

# In another terminal
ps aux | grep python
```

Check memory doesn't grow excessively

### 23. Concurrent Reviews

Test multiple PRs being reviewed simultaneously:

Create multiple PRs and assign bot to all:

Checklist:
- [ ] All reviews complete
- [ ] No interference between reviews
- [ ] Server remains stable

## Security Testing

### 24. Webhook Signature Bypass

Try to send webhook without valid signature:

```bash
curl -X POST http://localhost:5000/webhook \
  -H "Content-Type: application/json" \
  -d '{"action": "assigned"}'
```

Expected: Should reject with 401 Unauthorized

### 25. Invalid Payload

Send malformed JSON:

```bash
curl -X POST http://localhost:5000/webhook \
  -H "Content-Type: application/json" \
  -H "X-Hub-Signature-256: sha256=fake" \
  -d 'invalid json'
```

Expected: Should handle gracefully without crashing

### 26. SQL Injection Attempts

Try to inject malicious input (though we don't use SQL):

Test with repo names like: `owner/repo'; DROP TABLE--`

Expected: Should handle as normal string

## Deployment Testing

### 27. Render Deployment

After deploying to Render:

- [ ] Service starts successfully
- [ ] Environment variables loaded correctly
- [ ] Health endpoint accessible: `https://your-app.onrender.com/health`
- [ ] Can process webhooks from GitHub
- [ ] Logs show proper execution

### 28. Cold Start Testing

On Render free tier, test cold start:

- [ ] Wait 15+ minutes for service to sleep
- [ ] Assign bot to PR
- [ ] Measure time to first response (should be ~30 seconds)
- [ ] Verify review completes successfully

### 29. Production Webhook

Configure production webhook and test:

- [ ] Webhook delivers successfully (200 OK)
- [ ] Review completes and posts to GitHub
- [ ] Logs are accessible and readable
- [ ] No errors in production logs

## Regression Testing

### 30. After Code Changes

Before deploying any updates:

- [ ] Run `python test_setup.py`
- [ ] Run manual test on known PR
- [ ] Test both initial review and re-review
- [ ] Check for new linter errors: `python -m pylint *.py`
- [ ] Verify all endpoints still work
- [ ] Test on local webhook server

## User Acceptance Testing

### 31. Real-World Scenarios

Test with actual development workflow:

**Scenario 1: Bug Fix PR**
- [ ] Create PR fixing a bug
- [ ] Assign bot
- [ ] Verify bot finds the fix appropriate
- [ ] Check comments are helpful

**Scenario 2: New Feature PR**
- [ ] Create PR with new feature
- [ ] Assign bot
- [ ] Verify bot reviews architecture
- [ ] Check for edge case suggestions

**Scenario 3: Refactoring PR**
- [ ] Create PR refactoring code
- [ ] Assign bot
- [ ] Verify bot understands refactoring
- [ ] Check comments are relevant

**Scenario 4: Documentation PR**
- [ ] Create PR with only docs changes
- [ ] Assign bot
- [ ] Verify bot handles appropriately

**Scenario 5: Fix and Re-review**
- [ ] Create PR with issues
- [ ] Get initial review with REQUEST_CHANGES
- [ ] Fix all issues
- [ ] Re-assign bot
- [ ] Verify bot approves the PR

## Test Results Template

Use this template to document your testing:

```markdown
## Test Run: [Date]

**Environment:**
- Python version: 
- OS: 
- Deployment: Local / Render / Railway

**Results:**

| Test # | Test Name | Status | Notes |
|--------|-----------|--------|-------|
| 1 | GitHub API Connection | ✅/❌ | |
| 2 | Groq API Connection | ✅/❌ | |
| ... | ... | ... | ... |

**Issues Found:**
1. [Issue description]
2. [Issue description]

**Action Items:**
- [ ] Fix issue #1
- [ ] Fix issue #2

**Overall Status:** Ready for Production / Needs Work
```

## Automated Testing (Future Enhancement)

Consider adding pytest tests:

```python
# test_agent.py
def test_has_prior_review():
    # Test the has_prior_review function
    pass

def test_webhook_signature_validation():
    # Test signature verification
    pass

def test_review_workflow():
    # Test end-to-end review workflow
    pass
```

Run with: `pytest test_agent.py`

## Continuous Testing

Set up monitoring for:
- [ ] Weekly test runs
- [ ] After any dependency updates
- [ ] Before major releases
- [ ] When GitHub API changes
- [ ] When Groq API changes

## Success Criteria

Before marking testing complete:

- [ ] All unit tests pass
- [ ] All integration tests pass
- [ ] All edge cases handled gracefully
- [ ] Security tests pass
- [ ] Performance is acceptable
- [ ] Deployment successful
- [ ] Real-world scenarios work
- [ ] No critical bugs found

## Maintenance Testing Schedule

- **Daily:** Health check endpoint
- **Weekly:** Manual test on sample PR
- **Monthly:** Full test suite
- **Before updates:** Regression testing
- **After incidents:** Root cause test

Happy testing! 🧪
