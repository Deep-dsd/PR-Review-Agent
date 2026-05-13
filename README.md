# PR Review Agent

An AI-powered code review bot that automatically reviews pull requests when assigned. Built with LangGraph, powered by Groq's LLaMA model, and integrated with GitHub webhooks.

## Features

- **Automated Code Review**: Analyzes code for bugs, security issues, code quality, and missing edge cases
- **Inline Comments**: Posts specific comments on problematic lines
- **Smart Re-reviews**: Checks if previous issues are addressed when re-assigned
- **Webhook-Driven**: Triggers automatically when the bot is assigned to a PR
- **Easy Deployment**: Deploy to free hosting platforms like Render or Railway

## How It Works

1. A developer creates a pull request
2. They assign the bot user to the PR
3. The bot automatically:
   - Fetches PR info and code changes
   - Analyzes the code for issues
   - Posts inline comments on specific lines
   - Submits a final review (APPROVE or REQUEST_CHANGES)
4. After fixing issues, the developer re-assigns the bot
5. The bot re-reviews and either approves or requests more changes

## Setup

### 1. Create a Bot GitHub Account

1. Create a new GitHub account (e.g., `my-review-bot`)
2. Go to Settings → Developer settings → Personal access tokens → Tokens (classic)
3. Generate a new token with these scopes:
   - `repo` (Full control of private repositories)
   - `write:discussion` (Access to discussions)
4. Copy the token (you'll need it later)

### 2. Add Bot as Collaborator

1. Go to your repository Settings → Collaborators
2. Add the bot account as a collaborator
3. Accept the invitation from the bot account

### 3. Configure Environment Variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your-groq-api-key-here
GITHUB_TOKEN=ghp_your_github_token_here
BOT_USERNAME=your-bot-username-here
WEBHOOK_SECRET=your-random-secret-string-here
PORT=5000
```

**Getting a Groq API Key:**
1. Go to [console.groq.com](https://console.groq.com)
2. Sign up or log in
3. Create an API key

**Webhook Secret:**
- Generate a random string using the included script: `python generate_secret.py`
- Or manually: `openssl rand -hex 32`
- Use the same value in both `.env` and GitHub webhook configuration

### 4. Install Dependencies

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 5. Verify Setup

Run the setup verification script to ensure everything is configured correctly:

```bash
python test_setup.py
```

This will check:
- All environment variables are set
- Required packages are installed
- GitHub API connection works
- Groq API connection works

## Local Testing

### Using ngrok for Webhook Testing

1. Install ngrok: [ngrok.com/download](https://ngrok.com/download)

2. Start the Flask server:
```bash
python webhook_server.py
```

3. In another terminal, expose the local server:
```bash
ngrok http 5000
```

4. Copy the ngrok URL (e.g., `https://abc123.ngrok.io`)

5. Configure GitHub webhook:
   - Go to repository Settings → Webhooks → Add webhook
   - Payload URL: `https://abc123.ngrok.io/webhook`
   - Content type: `application/json`
   - Secret: Your `WEBHOOK_SECRET` value
   - Events: Select "Pull requests" only
   - Active: ✓

6. Create a test PR and assign the bot to test!

## Deployment

### Deploy to Render (Recommended - Free Tier Available)

1. Push your code to GitHub (make sure `.env` is in `.gitignore`)

2. Go to [render.com](https://render.com) and sign up

3. Click "New +" → "Web Service"

4. Connect your GitHub repository

5. Render will detect `render.yaml` and auto-configure

6. Add environment variables in Render dashboard:
   - `GROQ_API_KEY`
   - `GITHUB_TOKEN`
   - `BOT_USERNAME`
   - `WEBHOOK_SECRET` (use same value as local)

7. Deploy! Render will provide a URL like `https://pr-review-agent.onrender.com`

8. Update GitHub webhook URL to your Render URL:
   - Payload URL: `https://pr-review-agent.onrender.com/webhook`

### Deploy to Railway (Alternative - Free Tier)

1. Push your code to GitHub

2. Go to [railway.app](https://railway.app) and sign up

3. Click "New Project" → "Deploy from GitHub repo"

4. Select your repository

5. Add environment variables in Railway dashboard:
   - `GROQ_API_KEY`
   - `GITHUB_TOKEN`
   - `BOT_USERNAME`
   - `WEBHOOK_SECRET`
   - `PORT` (Railway auto-provides this, but set to 5000 if needed)

6. Railway will auto-deploy and provide a URL

7. Configure GitHub webhook with your Railway URL

## Usage

### Trigger Initial Review

1. Create a pull request
2. Assign the bot user to the PR
3. The bot will automatically review and post comments

### Trigger Re-review

1. Make changes based on the bot's feedback
2. Push new commits to the PR
3. Re-assign the bot to the PR (unassign first if still assigned)
4. The bot will check if issues are resolved

## Helper Scripts

The project includes several helper scripts to make development and deployment easier:

- `test_setup.py` - Verify all environment variables and dependencies are configured
- `manual_test.py` - Manually test the agent on a specific PR without webhooks
- `generate_secret.py` - Generate a secure webhook secret

### Manual Testing

Test the agent on a specific PR without setting up webhooks:

```bash
# Initial review
python manual_test.py owner/repo 123

# Re-review
python manual_test.py owner/repo 123 --re-review

# Auto-detect review mode
python manual_test.py owner/repo 123 --auto
```

## Project Structure

```
pr-review-agent/
├── main.py                 # LangGraph agent logic
├── webhook_server.py       # Flask webhook server
├── state.py               # State definition for LangGraph
├── tools/
│   └── github_tools.py    # GitHub API tools
├── requirements.txt       # Python dependencies
├── render.yaml           # Render deployment config
├── Procfile              # Heroku deployment config
├── test_setup.py         # Setup verification script
├── manual_test.py        # Manual testing script
├── generate_secret.py    # Webhook secret generator
├── .env                  # Environment variables (not in git)
├── .env.example          # Example environment file
├── .gitignore           # Git ignore rules
├── README.md            # This file
└── DEPLOYMENT.md        # Detailed deployment guide
```

## Troubleshooting

### Bot doesn't respond when assigned

1. Check webhook delivery in GitHub:
   - Settings → Webhooks → Click your webhook → Recent Deliveries
   - Look for errors or failed deliveries

2. Check server logs:
   - Render: Dashboard → Logs tab
   - Railway: Project → Deployments → Logs

3. Verify environment variables are set correctly

4. Test the health endpoint: `https://your-app-url.com/health`

### "Invalid signature" error

- Make sure `WEBHOOK_SECRET` in `.env` matches the secret in GitHub webhook settings
- The secret must be exactly the same in both places

### Bot reviews but doesn't post comments

- Check that `GITHUB_TOKEN` has correct permissions (`repo` and `write:discussion`)
- Verify the bot account has collaborator access to the repository
- Check for API rate limits in logs

### Review takes too long / times out

- Free hosting platforms may have cold starts (first request takes longer)
- Consider upgrading to a paid plan for better performance
- Check Groq API rate limits

### "Recursion limit" error

- The agent makes multiple tool calls to complete a review
- Current limit is 25 iterations, which should be enough
- If needed, increase `recursion_limit` in `main.py`

## Configuration

### Customizing the Review Behavior

Edit `SYSTEM_PROMPT` in `main.py` to change what the bot looks for:

```python
SYSTEM_PROMPT = """You are an expert code reviewer bot...
```

### Changing the AI Model

Edit `main.py` to use a different Groq model:

```python
llm = ChatGroq(model="llama-3.3-70b-versatile")  # or "mixtral-8x7b-32768", etc.
```

## Limitations (v1)

- No webhook retry handling (if bot fails, manually re-assign)
- No conversation state persistence between reviews
- Single-threaded processing (one review at a time)
- No admin dashboard or monitoring UI
- Free hosting may have cold start delays (10-30 seconds)

## Security

- Never commit `.env` file to git
- Use strong random strings for `WEBHOOK_SECRET`
- Rotate `GITHUB_TOKEN` regularly
- Webhook signatures are verified to prevent unauthorized requests
- Bot only has access to repositories where it's added as collaborator

## Contributing

This is a POC/v1 project. Feel free to fork and enhance!

Possible improvements:
- Add support for multiple repositories
- Implement conversation threading
- Add a web dashboard for monitoring
- Support for GitHub Apps (instead of personal access tokens)
- Queue system for handling multiple PRs
- Configurable review rules per repository

## License

MIT License - feel free to use and modify!

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review GitHub webhook delivery logs
3. Check application logs on your hosting platform
4. Verify all environment variables are set correctly
