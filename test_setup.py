#!/usr/bin/env python3
"""
Quick setup verification script for PR Review Agent.
Run this to verify all environment variables and dependencies are configured correctly.
"""

import os
import sys
from dotenv import load_dotenv

def test_env_vars():
    """Check if all required environment variables are set."""
    print("Checking environment variables...")
    
    required_vars = [
        "GROQ_API_KEY",
        "GITHUB_TOKEN",
        "BOT_USERNAME",
        "WEBHOOK_SECRET"
    ]
    
    missing = []
    for var in required_vars:
        value = os.getenv(var)
        if not value or value.startswith("your-"):
            missing.append(var)
            print(f"  ❌ {var}: Not set or using placeholder value")
        else:
            print(f"  ✅ {var}: Set")
    
    return len(missing) == 0, missing

def test_imports():
    """Check if all required packages are installed."""
    print("\nChecking required packages...")
    
    packages = [
        ("flask", "Flask"),
        ("dotenv", "python-dotenv"),
        ("github", "PyGithub"),
        ("langchain_groq", "langchain-groq"),
        ("langgraph", "langgraph"),
    ]
    
    missing = []
    for module, package in packages:
        try:
            __import__(module)
            print(f"  ✅ {package}: Installed")
        except ImportError:
            missing.append(package)
            print(f"  ❌ {package}: Not installed")
    
    return len(missing) == 0, missing

def test_github_connection():
    """Test GitHub API connection."""
    print("\nTesting GitHub connection...")
    
    try:
        from github import Github, Auth
        token = os.getenv("GITHUB_TOKEN")
        
        if not token or token.startswith("ghp_your_"):
            print("  ⚠️  Cannot test: GITHUB_TOKEN not configured")
            return False
        
        auth = Auth.Token(token)
        g = Github(auth=auth)
        user = g.get_user()
        print(f"  ✅ Connected as: {user.login}")
        return True
    except Exception as e:
        print(f"  ❌ Connection failed: {e}")
        return False

def test_groq_connection():
    """Test Groq API connection."""
    print("\nTesting Groq connection...")
    
    try:
        from langchain_groq import ChatGroq
        api_key = os.getenv("GROQ_API_KEY")
        
        if not api_key or api_key.startswith("your-"):
            print("  ⚠️  Cannot test: GROQ_API_KEY not configured")
            return False
        
        llm = ChatGroq(model="llama-3.3-70b-versatile")
        response = llm.invoke("Say 'test successful' and nothing else")
        print(f"  ✅ Connected successfully")
        print(f"     Response: {response.content}")
        return True
    except Exception as e:
        print(f"  ❌ Connection failed: {e}")
        return False

def main():
    print("=" * 60)
    print("PR Review Agent - Setup Verification")
    print("=" * 60)
    
    # Load environment variables
    load_dotenv()
    
    # Run tests
    env_ok, missing_env = test_env_vars()
    imports_ok, missing_imports = test_imports()
    
    print("\n" + "=" * 60)
    
    if not env_ok:
        print("\n⚠️  Missing environment variables:")
        for var in missing_env:
            print(f"   - {var}")
        print("\nPlease configure them in your .env file")
        print("See .env.example for reference")
    
    if not imports_ok:
        print("\n⚠️  Missing packages:")
        for pkg in missing_imports:
            print(f"   - {pkg}")
        print("\nInstall them with: pip install -r requirements.txt")
    
    if env_ok and imports_ok:
        print("\n✅ Basic setup complete!")
        print("\nRunning connection tests...")
        
        github_ok = test_github_connection()
        groq_ok = test_groq_connection()
        
        print("\n" + "=" * 60)
        print("Summary:")
        print("=" * 60)
        print(f"Environment variables: {'✅ OK' if env_ok else '❌ Missing'}")
        print(f"Required packages: {'✅ OK' if imports_ok else '❌ Missing'}")
        print(f"GitHub connection: {'✅ OK' if github_ok else '❌ Failed'}")
        print(f"Groq connection: {'✅ OK' if groq_ok else '❌ Failed'}")
        
        if env_ok and imports_ok and github_ok and groq_ok:
            print("\n🎉 All checks passed! You're ready to run the agent.")
            print("\nNext steps:")
            print("1. Test locally: python webhook_server.py")
            print("2. Use ngrok to expose: ngrok http 5000")
            print("3. Configure GitHub webhook with ngrok URL")
            print("4. Create a test PR and assign your bot!")
            return 0
        else:
            print("\n⚠️  Some checks failed. Please fix the issues above.")
            return 1
    else:
        return 1

if __name__ == "__main__":
    sys.exit(main())
