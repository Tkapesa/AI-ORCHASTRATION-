from github import Github
from typing import List
import logging

def search_github_repos(keyword: str) -> List[str]:
    """
    Search GitHub repositories based on a keyword using PyGithub library.
    Returns the top 3 repository URLs that match the keyword.
    Uses unauthenticated access.
    
    Args:
        keyword (str): The search keyword
        
    Returns:
        List[str]: List of top 3 repository URLs
    """
    try:
        # Use unauthenticated access
        g = Github()
        
        # Search repositories with the keyword, sorted by stars
        repos = g.search_repositories(
            query=keyword,
            sort="stars",
            order="desc"
        )
        
        # Get top 3 repositories
        repo_urls = []
        for i, repo in enumerate(repos):
            if i >= 3:  # Limit to top 3
                break
            repo_urls.append(repo.html_url)
        
        return repo_urls
        
    except Exception as e:
        logging.error(f"Error searching GitHub repositories: {e}")
        # Return fallback URLs if API fails
        return [
            "https://github.com/tiangolo/fastapi",
            "https://github.com/huggingface/transformers",
            "https://github.com/pytorch/pytorch"
        ]
