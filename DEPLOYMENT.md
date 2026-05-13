# Deployment Guide

This guide walks you through deploying the PR Review Agent to production.

## Pre-Deployment Checklist

- [ ] Bot GitHub account created
- [ ] GitHub Personal Access Token generated with `repo` and `write:discussion` scopes
- [ ] Groq API key obtained
- [ ] Bot added as collaborator to target repositories
- [ ] Tested locally with ngrok

## Option 1: Deploy to Render (Recommended)

### Why Render?
- Free tier available (750 hours/month)
- Auto-deploys from GitHub
- Simple configuration with `render.yaml`
- Built-in SSL certificates

### Steps

1. **Push to GitHub**
   ```bash
   git init
   git add .
   git commit -m "Initial commit: PR Review Agent"
   git remote add origin https://github.com/your-username/pr-review-agent.git
   git push -u origin main
   ```

2. **Sign up for Render**
   - Go to [render.com](https://render.com)
   - Sign up with GitHub

3. **Create New Web Service**
   - Click "New +" → "Web Service"
   - Connect your GitHub repository
   - Render will auto-detect `render.yaml`

4. **Configure Environment Variables**
   
   Go to your service → Environment tab and add:
   
   | Variable | Value | Notes |
   |----------|-------|-------|
   | `GROQ_API_KEY` | `gsk_...` | From console.groq.com |
   | `GITHUB_TOKEN` | `ghp_...` | From GitHub settings |
   | `BOT_USERNAME` | `your-bot-username` | Your bot's GitHub username |
   | `WEBHOOK_SECRET` | Auto-generated | Render generates this |
   | `PORT` | `10000` | Render default port |

5. **Deploy**
   - Click "Create Web Service"
   - Wait for deployment to complete
   - Copy your service URL: `https://pr-review-agent-xyz.onrender.com`

6. **Configure GitHub Webhook**
   - Go to your repository → Settings → Webhooks
   - Click "Add webhook"
   - Payload URL: `https://pr-review-agent-xyz.onrender.com/webhook`
   - Content type: `application/json`
   - Secret: Copy from Render environment variables
   - Events: Select "Pull requests" only
   - Active: ✓
   - Click "Add webhook"

7. **Test the Deployment**
   - Visit `https://pr-review-agent-xyz.onrender.com/health`
   - Should return: `{"status": "healthy"}`
   - Create a test PR and assign your bot

### Render Free Tier Limitations

- Sleeps after 15 minutes of inactivity
- First request after sleep takes ~30 seconds (cold start)
- 750 hours/month free tier (enough for most use cases)
- 512 MB RAM

### Monitoring on Render

- View logs: Dashboard → Your Service → Logs
- Check metrics: Dashboard → Your Service → Metrics
- Recent webhook deliveries: GitHub → Settings → Webhooks → Recent Deliveries

## Option 2: Deploy to Railway

### Why Railway?
- Free $5 credit per month
- Simple deployment
- Good for hobby projects

### Steps

1. **Push to GitHub** (if not already done)

2. **Sign up for Railway**
   - Go to [railway.app](https://railway.app)
   - Sign up with GitHub

3. **Create New Project**
   - Click "New Project"
   - Select "Deploy from GitHub repo"
   - Choose your repository

4. **Configure Environment Variables**
   
   Go to Variables tab and add:
   - `GROQ_API_KEY`
   - `GITHUB_TOKEN`
   - `BOT_USERNAME`
   - `WEBHOOK_SECRET` (generate with `openssl rand -hex 32`)
   - `PORT=5000`

5. **Deploy**
   - Railway auto-deploys
   - Copy your service URL from the deployment

6. **Configure GitHub Webhook**
   - Same as Render steps above
   - Use your Railway URL

### Railway Pricing

- $5 free credit per month
- ~$0.000463/GB-hour for memory
- Typically costs $1-3/month for light usage

## Option 3: Deploy to Your Own Server

### Requirements
- Ubuntu/Debian server with Python 3.9+
- Domain name (optional but recommended)
- Nginx for reverse proxy
- SSL certificate (Let's Encrypt)

### Quick Setup

1. **SSH into your server**
   ```bash
   ssh user@your-server.com
   ```

2. **Install dependencies**
   ```bash
   sudo apt update
   sudo apt install python3-pip python3-venv nginx certbot python3-certbot-nginx
   ```

3. **Clone and setup**
   ```bash
   git clone https://github.com/your-username/pr-review-agent.git
   cd pr-review-agent
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   cp .env.example .env
   nano .env  # Edit with your values
   ```

5. **Create systemd service**
   ```bash
   sudo nano /etc/systemd/system/pr-review-agent.service
   ```
   
   Add:
   ```ini
   [Unit]
   Description=PR Review Agent
   After=network.target

   [Service]
   User=your-user
   WorkingDirectory=/home/your-user/pr-review-agent
   Environment="PATH=/home/your-user/pr-review-agent/venv/bin"
   ExecStart=/home/your-user/pr-review-agent/venv/bin/gunicorn -w 4 -b 0.0.0.0:5000 webhook_server:app
   Restart=always

   [Install]
   WantedBy=multi-user.target
   ```

6. **Configure Nginx**
   ```bash
   sudo nano /etc/nginx/sites-available/pr-review-agent
   ```
   
   Add:
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;

       location / {
           proxy_pass http://127.0.0.1:5000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

7. **Enable and start services**
   ```bash
   sudo ln -s /etc/nginx/sites-available/pr-review-agent /etc/nginx/sites-enabled/
   sudo systemctl enable pr-review-agent
   sudo systemctl start pr-review-agent
   sudo systemctl restart nginx
   ```

8. **Setup SSL**
   ```bash
   sudo certbot --nginx -d your-domain.com
   ```

9. **Configure GitHub webhook** with `https://your-domain.com/webhook`

## Post-Deployment

### Verify Everything Works

1. **Check health endpoint**
   ```bash
   curl https://your-app-url.com/health
   ```
   Should return: `{"status": "healthy"}`

2. **Test webhook delivery**
   - Create a test PR in your repository
   - Assign your bot user
   - Check webhook delivery in GitHub Settings → Webhooks → Recent Deliveries
   - Look for 200 OK response

3. **Check logs**
   - Render: Dashboard → Logs
   - Railway: Project → Deployments → Logs
   - Self-hosted: `sudo journalctl -u pr-review-agent -f`

### Troubleshooting

**Bot doesn't respond:**
1. Check webhook delivery status in GitHub
2. Verify webhook signature is correct
3. Check application logs for errors
4. Verify BOT_USERNAME matches actual bot username

**Cold start issues (Render free tier):**
- First request takes ~30 seconds
- Consider upgrading to paid tier for always-on
- Or use Railway with reserved instance

**Rate limiting:**
- Groq has rate limits on free tier
- GitHub has API rate limits
- Monitor usage and upgrade if needed

**Review fails partway:**
- Check recursion limit in `main.py`
- Verify GitHub token has correct permissions
- Check for API errors in logs

## Monitoring and Maintenance

### Regular Checks

- Monitor webhook delivery success rate
- Check application logs for errors
- Verify bot account credentials are valid
- Monitor Groq API usage
- Check GitHub API rate limit status

### Updating the Application

**On Render/Railway:**
1. Push changes to GitHub
2. Platform auto-deploys
3. Monitor deployment logs

**Self-hosted:**
```bash
cd pr-review-agent
git pull
source venv/bin/activate
pip install -r requirements.txt
sudo systemctl restart pr-review-agent
```

### Security Best Practices

- [ ] Rotate GitHub token every 90 days
- [ ] Use strong webhook secret
- [ ] Keep dependencies updated
- [ ] Monitor for security vulnerabilities
- [ ] Enable 2FA on bot GitHub account
- [ ] Review bot permissions regularly

## Cost Estimates

### Free Tier (Suitable for personal/small projects)

- **Hosting:** Render free tier (with cold starts)
- **Groq API:** Free tier (rate limited)
- **GitHub:** Free for public repos
- **Total:** $0/month

### Paid Tier (For production use)

- **Hosting:** Render Pro ($7/month) or Railway ($5-10/month)
- **Groq API:** Pay-as-you-go (typically $1-5/month)
- **GitHub:** Free for public repos, $4-21/month for private
- **Total:** $8-30/month depending on usage

## Next Steps

After successful deployment:

1. Test with a real PR
2. Monitor first few reviews closely
3. Adjust system prompt if needed
4. Add more repositories
5. Gather feedback from team
6. Consider adding features like:
   - Custom review rules per repository
   - Web dashboard for monitoring
   - Slack/Discord notifications
   - Review analytics

## Support

For deployment issues:
- Check application logs first
- Verify all environment variables
- Test webhook delivery in GitHub
- Review troubleshooting section above
