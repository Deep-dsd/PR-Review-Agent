import os
import hmac
import hashlib
import logging
from threading import Thread
from flask import Flask, request, jsonify
from dotenv import load_dotenv
from main import run_initial_review, run_re_review, has_prior_review

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")
BOT_USERNAME = os.getenv("BOT_USERNAME")
PORT = int(os.getenv("PORT", 5000))


def verify_signature(payload_body, signature_header):
    """Verify that the payload was sent from GitHub by validating SHA256."""
    if not WEBHOOK_SECRET:
        logger.warning("WEBHOOK_SECRET not set, skipping signature verification")
        return True
    
    if not signature_header:
        return False
    
    hash_object = hmac.new(
        WEBHOOK_SECRET.encode('utf-8'),
        msg=payload_body,
        digestmod=hashlib.sha256
    )
    expected_signature = "sha256=" + hash_object.hexdigest()
    
    return hmac.compare_digest(expected_signature, signature_header)


def process_review(repo_name: str, pr_number: int, phase: str):
    """Process the review in a background thread."""
    try:
        logger.info(f"Processing {phase} for PR #{pr_number} in {repo_name}")
        
        if phase == "initial":
            run_initial_review(repo_name, pr_number)
        elif phase == "re-review":
            run_re_review(repo_name, pr_number)
        
        logger.info(f"Completed {phase} for PR #{pr_number} in {repo_name}")
    except Exception as e:
        logger.error(f"Error processing review: {e}", exc_info=True)


@app.route('/webhook', methods=['POST'])
def handle_webhook():
    """Handle incoming GitHub webhook events."""
    try:
        # Get the signature from headers
        signature = request.headers.get('X-Hub-Signature-256')
        
        # Verify the signature
        if not verify_signature(request.data, signature):
            logger.warning("Invalid webhook signature")
            return jsonify({"error": "Invalid signature"}), 401
        
        # Get the event type
        event_type = request.headers.get('X-GitHub-Event')
        
        if event_type != 'pull_request':
            logger.info(f"Ignoring event type: {event_type}")
            return jsonify({"status": "ignored", "reason": "not a pull_request event"}), 200
        
        # Parse the payload
        payload = request.json
        action = payload.get('action')
        
        logger.info(f"Received pull_request event with action: {action}")
        
        # Only handle 'assigned' action
        if action != 'assigned':
            logger.info(f"Ignoring action: {action}")
            return jsonify({"status": "ignored", "reason": f"action is {action}"}), 200
        
        # Check if the bot was assigned
        assignee = payload.get('assignee', {})
        assignee_login = assignee.get('login')
        
        if not assignee_login:
            logger.info("No assignee found in payload")
            return jsonify({"status": "ignored", "reason": "no assignee"}), 200
        
        if assignee_login != BOT_USERNAME:
            logger.info(f"Assignee {assignee_login} is not the bot ({BOT_USERNAME})")
            return jsonify({"status": "ignored", "reason": "not assigned to bot"}), 200
        
        # Extract PR details
        pr_data = payload.get('pull_request', {})
        pr_number = pr_data.get('number')
        repo_data = payload.get('repository', {})
        repo_name = repo_data.get('full_name')
        
        if not pr_number or not repo_name:
            logger.error("Missing PR number or repo name in payload")
            return jsonify({"error": "Invalid payload"}), 400
        
        logger.info(f"Bot assigned to PR #{pr_number} in {repo_name}")
        
        # Determine if this is initial review or re-review
        phase = "re-review" if has_prior_review(repo_name, pr_number) else "initial"
        
        logger.info(f"Starting {phase} for PR #{pr_number}")
        
        # Start processing in background thread
        thread = Thread(target=process_review, args=(repo_name, pr_number, phase))
        thread.daemon = True
        thread.start()
        
        return jsonify({
            "status": "accepted",
            "phase": phase,
            "pr": pr_number,
            "repo": repo_name
        }), 200
        
    except Exception as e:
        logger.error(f"Error handling webhook: {e}", exc_info=True)
        return jsonify({"error": "Internal server error"}), 500


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({"status": "healthy"}), 200


@app.route('/', methods=['GET'])
def index():
    """Root endpoint."""
    return jsonify({
        "name": "PR Review Agent",
        "status": "running",
        "bot_username": BOT_USERNAME
    }), 200


if __name__ == '__main__':
    if not BOT_USERNAME:
        logger.error("BOT_USERNAME environment variable not set!")
        exit(1)
    
    logger.info(f"Starting webhook server on port {PORT}")
    logger.info(f"Bot username: {BOT_USERNAME}")
    
    # Use gunicorn in production, Flask dev server for local testing
    app.run(host='0.0.0.0', port=PORT, debug=False)
