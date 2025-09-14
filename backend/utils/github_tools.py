import os
from github import Github
from typing import List
import logging

def search_github_repos(keyword: str) -> List[str]:
    """
    Search GitHub repositories based on a keyword using PyGithub library.
    Returns the top repositories that match the keyword.
    Uses GitHub API token if available for higher rate limits.
    
    Args:
        keyword (str): The search keyword
        
    Returns:
        List[str]: List of repository URLs
    """
    try:
        # Get API token from environment
        github_token = os.getenv("GITHUB_API_TOKEN")
        max_results = int(os.getenv("GITHUB_MAX_RESULTS", "5"))
        
        # Use authenticated access if token is available
        if github_token and github_token != "your_github_token_here":
            g = Github(github_token)
            logging.info("Using authenticated GitHub API access")
        else:
            g = Github()
            logging.warning("Using unauthenticated GitHub API access (rate limited)")
        
        # Search repositories with the keyword, sorted by stars
        repos = g.search_repositories(
            query=keyword,
            sort="stars",
            order="desc"
        )
        
        # Get top repositories
        repo_urls = []
        for i, repo in enumerate(repos):
            if i >= max_results:
                break
            repo_urls.append(repo.html_url)
        
        logging.info(f"Found {len(repo_urls)} GitHub repositories for keyword: {keyword}")
        return repo_urls
        
    except Exception as e:
        logging.error(f"Error searching GitHub repositories: {e}")
        # Return fallback URLs if API fails
        fallback_repos = [
            "https://github.com/tiangolo/fastapi",
            "https://github.com/huggingface/transformers",
            "https://github.com/pytorch/pytorch"
        ]
        logging.info(f"Returning fallback repositories for keyword: {keyword}")
        return fallback_repos
