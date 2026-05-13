from dotenv import load_dotenv
load_dotenv()

import os
from github import Github, Auth

token = os.getenv("GITHUB_TOKEN")
auth = Auth.Token(token)
g = Github(auth=auth)

rate = g.get_rate_limit()
print(f"Rate: {rate.rate}")
print(f"Resources: {rate.resources}")