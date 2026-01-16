import os
import shutil
import subprocess
from backend.validators import validate_github_url

class RepoCloner:
    def __init__(self, clone_dir="cloned_repos"):
        self.base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.clone_dir = os.path.join(self.base_dir, clone_dir)
        if not os.path.exists(self.clone_dir):
            os.makedirs(self.clone_dir)

    def clone_repo(self, repo_url):
        validate_github_url(repo_url)
        repo_name = repo_url.rstrip("/").split("/")[-1]
        if repo_name.endswith(".git"):
            repo_name = repo_name[:-4]
            
        target_path = os.path.join(self.clone_dir, repo_name)
        
        # Clean up previous clone if exists
        if os.path.exists(target_path):
            shutil.rmtree(target_path)
            
        try:
            subprocess.check_call(["git", "clone", repo_url, target_path])
            return target_path
        except subprocess.CalledProcessError as e:
            raise Exception(f"Failed to clone repository: {e}")
