# Quick Start Guide

Get your PR Review Agent running in under 10 minutes.

## Prerequisites

- Python 3.9 or higher
- A GitHub account for the bot
- A Groq account (free tier available)

## Step 1: Clone and Setup (2 minutes)

```bash
# Clone the repository
git clone <your-repo-url>
cd pr-review-agent

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Step 2: Get API Keys (3 minutes)

### Groq API Key
1. Go to [console.groq.com](https://console.groq.com)
2. Sign up (free)
3. Create an API key
4. Copy it (starts with `gsk_`)

### GitHub Token
1. Go to GitHub Settings → Developer settings → Personal access tokens → Tokens (classic)
2. Generate new token
3. Select scopes: `repo` and `write:discussion`
4. Copy the token (starts with `ghp_`)

## Step 3: Create Bot Account (2 minutes)

1. Log out of GitHub
2. Create a new GitHub account (e.g., `my-review-bot`)
3. Add this account as a collaborator to your test repository

## Step 4: Configure Environment (1 minute)

```bash
# Copy example environment file
cp .env.example .env

# Generate webhook secret
python generate_secret.py

# Edit .env with your values
nano .env  # or use your favorite editor
```

Your `.env` should look like:
```env
GROQ_API_KEY=gsk_your_actual_key_here
GITHUB_TOKEN=ghp_your_actual_token_here
BOT_USERNAME=my-review-bot
WEBHOOK_SECRET=<output from generate_secret.py>
PORT=5000
```

## Step 5: Verify Setup (30 seconds)

```bash
python test_setup.py
```

If all checks pass, you're ready to go!

## Step 6: Test Locally (2 minutes)

### Option A: Manual Test (No Webhooks)

```bash
# Replace with your repo and PR number
python manual_test.py owner/repo 1
```

### Option B: With Webhooks (Using ngrok)

Terminal 1:
```bash
python webhook_server.py
```

Terminal 2:
```bash
# Install ngrok from https://ngrok.com/download
ngrok http 5000
```

Copy the ngrok URL (e.g., `https://abc123.ngrok.io`)

## Step 7: Configure GitHub Webhook (2 minutes)

1. Go to your repository → Settings → Webhooks → Add webhook
2. Fill in:
   - Payload URL: `https://abc123.ngrok.io/webhook`
   - Content type: `application/json`
   - Secret: Your `WEBHOOK_SECRET` from `.env`
   - Events: Select "Pull requests" only
3. Click "Add webhook"

## Step 8: Test It! (1 minute)

1. Create a test pull request
2. Assign your bot user to the PR
3. Watch the magic happen!

The bot will:
- Analyze the code
- Post inline comments
- Submit a review (APPROVE or REQUEST_CHANGES)

## Next Steps

### Deploy to Production

Choose a hosting platform:

- **Render** (Recommended, Free tier): See [DEPLOYMENT.md](DEPLOYMENT.md#option-1-deploy-to-render-recommended)
- **Railway** (Free $5/month): See [DEPLOYMENT.md](DEPLOYMENT.md#option-2-deploy-to-railway)
- **Your own server**: See [DEPLOYMENT.md](DEPLOYMENT.md#option-3-deploy-to-your-own-server)

### Customize the Agent

Edit `main.py` to customize:
- The system prompt (what the bot looks for)
- The AI model (try different Groq models)
- Review behavior and logic

### Add More Repositories

1. Add bot as collaborator to other repos
2. Configure webhooks for each repo
3. Use the same bot account across all repos

## Troubleshooting

### Bot doesn't respond

Check in order:
1. ✅ Webhook delivery in GitHub (Settings → Webhooks → Recent Deliveries)
2. ✅ Server logs (terminal running `webhook_server.py`)
3. ✅ Environment variables (run `python test_setup.py`)
4. ✅ Bot has collaborator access to the repo

### "Invalid signature" error

- Make sure `WEBHOOK_SECRET` in `.env` matches GitHub webhook secret exactly
- No extra spaces or quotes

### Import errors

```bash
# Make sure virtual environment is activated
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

### Connection errors

```bash
# Test your setup
python test_setup.py

# Check API keys are correct
# Verify network connection
```

## Common Questions

**Q: Can I use this for multiple repositories?**  
A: Yes! Add the bot to each repo and configure webhooks for each one.

**Q: How much does it cost?**  
A: Free tier is available for both Groq and Render. See [DEPLOYMENT.md](DEPLOYMENT.md#cost-estimates) for details.

**Q: Can I customize what the bot reviews?**  
A: Yes! Edit the `SYSTEM_PROMPT` in `main.py`.

**Q: Does it work with private repositories?**  
A: Yes, as long as the bot has collaborator access.

**Q: How do I trigger a re-review?**  
A: Just re-assign the bot to the PR after making changes.

## Getting Help

1. Check [README.md](README.md) for detailed documentation
2. See [DEPLOYMENT.md](DEPLOYMENT.md) for deployment guides
3. Review [Troubleshooting](#troubleshooting) section above
4. Check application logs for error messages

## Success Checklist

- [ ] Virtual environment created and activated
- [ ] Dependencies installed
- [ ] API keys obtained (Groq + GitHub)
- [ ] Bot GitHub account created
- [ ] Bot added as collaborator
- [ ] `.env` file configured
- [ ] `test_setup.py` passes all checks
- [ ] Manual test successful OR webhook test successful
- [ ] GitHub webhook configured
- [ ] Test PR reviewed by bot

If all checked, congratulations! Your PR Review Agent is working! 🎉

## What's Next?

- Deploy to production (see [DEPLOYMENT.md](DEPLOYMENT.md))
- Add to more repositories
- Customize the review behavior
- Share with your team
- Gather feedback and iterate

Happy reviewing! 🤖
