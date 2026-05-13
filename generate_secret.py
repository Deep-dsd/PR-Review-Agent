#!/usr/bin/env python3
"""
Generate a secure random webhook secret.
Run this to create a strong secret for WEBHOOK_SECRET environment variable.
"""

import secrets

def generate_webhook_secret(length=32):
    """Generate a cryptographically strong random secret."""
    return secrets.token_hex(length)

if __name__ == "__main__":
    secret = generate_webhook_secret()
    print("=" * 70)
    print("Generated Webhook Secret")
    print("=" * 70)
    print()
    print(f"  {secret}")
    print()
    print("Add this to your .env file:")
    print(f"  WEBHOOK_SECRET={secret}")
    print()
    print("And use the same value in your GitHub webhook configuration.")
    print("=" * 70)
