"""
GitHub Repository Cloner
Handles automated repository cloning with post-setup automation
"""

import os
import json
import asyncio
import aiofiles
import aiohttp
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime
import hashlib
import re
from urllib.parse import urlparse

class RepositoryCloner:
    def __init__(self, repos_dir: str = "./repos"):
        self.repos_dir = Path(repos_dir)
        self.repos_dir.mkdir(exist_ok=True)
        self.clones_registry = self.repos_dir / "clones_registry.json"
        self.active_clones = {}
        
    def parse_github_url(self, url: str) -> Dict[str, str]:
        """Parse GitHub URL and extract repository information"""
        # Clean URL
        url = url.strip()
        if not url.startswith(('http://', 'https://')):
            url = f"https://{url}"
        
        # Parse URL
        parsed = urlparse(url)
        if parsed.netloc not in ['github.com', 'www.github.com']:
            raise ValueError("Only GitHub URLs are supported")
        
        # Extract owner and repo from path
        path_parts = [p for p in parsed.path.split('/') if p]
        if len(path_parts) < 2:
            raise ValueError("Invalid GitHub URL format. Expected: github.com/owner/repo")
        
        owner = path_parts[0]
        repo = path_parts[1]
        
        # Remove .git suffix if present
        if repo.endswith('.git'):
            repo = repo[:-4]
        
        return {
            "owner": owner,
            "repo": repo,
            "full_name": f"{owner}/{repo}",
            "clone_url": f"https://github.com/{owner}/{repo}.git",
            "api_url": f"https://api.github.com/repos/{owner}/{repo}",
            "web_url": f"https://github.com/{owner}/{repo}"
        }
    
    async def get_repository_info(self, github_url: str) -> Dict[str, Any]:
        """Get comprehensive repository information from GitHub API"""
        try:
            repo_data = self.parse_github_url(github_url)
            
            # Fetch repository info from GitHub API
            async with aiohttp.ClientSession() as session:
                headers = {}
                # Add GitHub token if available
                github_token = os.getenv('GITHUB_API_TOKEN')
                if github_token:
                    headers['Authorization'] = f'token {github_token}'
                
                async with session.get(repo_data["api_url"], headers=headers) as response:
                    if response.status == 404:
                        raise ValueError(f"Repository '{repo_data['full_name']}' not found")
                    elif response.status == 403:
                        raise ValueError("GitHub API rate limit exceeded. Add GITHUB_API_TOKEN to increase limits.")
                    elif response.status != 200:
                        raise ValueError(f"GitHub API error: {response.status}")
                    
                    api_data = await response.json()
            
            # Extract comprehensive repository information
            repo_info = {
                "name": api_data["name"],
                "full_name": api_data["full_name"],
                "owner": api_data["owner"]["login"],
                "description": api_data.get("description", "No description"),
                "language": api_data.get("language"),
                "languages_url": api_data.get("languages_url"),
                "stars": api_data.get("stargazers_count", 0),
                "forks": api_data.get("forks_count", 0),
                "size": api_data.get("size", 0),  # Size in KB
                "default_branch": api_data.get("default_branch", "main"),
                "topics": api_data.get("topics", []),
                "license": api_data.get("license", {}).get("name") if api_data.get("license") else None,
                "created_at": api_data.get("created_at"),
                "updated_at": api_data.get("updated_at"),
                "pushed_at": api_data.get("pushed_at"),
                "clone_url": api_data["clone_url"],
                "ssh_url": api_data["ssh_url"],
                "web_url": api_data["html_url"],
                "api_url": api_data["url"],
                "archived": api_data.get("archived", False),
                "disabled": api_data.get("disabled", False),
                "private": api_data.get("private", False),
                "fork": api_data.get("fork", False)
            }
            
            return repo_info
            
        except aiohttp.ClientError as e:
            raise ValueError(f"Network error fetching repository info: {str(e)}")
        except Exception as e:
            raise ValueError(f"Error fetching repository info: {str(e)}")
    
    async def get_repository_languages(self, repo_info: Dict[str, Any]) -> Dict[str, int]:
        """Get detailed language breakdown for the repository"""
        try:
            languages_url = repo_info.get("languages_url")
            if not languages_url:
                return {}
            
            async with aiohttp.ClientSession() as session:
                headers = {}
                github_token = os.getenv('GITHUB_API_TOKEN')
                if github_token:
                    headers['Authorization'] = f'token {github_token}'
                
                async with session.get(languages_url, headers=headers) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        return {}
        except:
            return {}
    
    async def detect_project_type(self, repo_info: Dict[str, Any]) -> Dict[str, Any]:
        """Detect project type and setup requirements"""
        detection = {
            "primary_language": repo_info.get("language", "Unknown"),
            "project_types": [],
            "setup_files": [],
            "potential_commands": [],
            "frameworks": [],
            "package_managers": []
        }
        
        # Get language breakdown
        languages = await self.get_repository_languages(repo_info)
        detection["language_breakdown"] = languages
        
        # Analyze by primary language
        primary_lang = detection["primary_language"]
        
        if primary_lang == "Python":
            detection["project_types"].append("Python")
            detection["setup_files"].extend(["requirements.txt", "setup.py", "pyproject.toml", "Pipfile"])
            detection["potential_commands"].extend([
                "pip install -r requirements.txt",
                "python setup.py install",
                "pip install -e ."
            ])
            detection["package_managers"].append("pip")
            
            # Check for specific Python frameworks
            if "django" in repo_info.get("description", "").lower():
                detection["frameworks"].append("Django")
            if "flask" in repo_info.get("description", "").lower():
                detection["frameworks"].append("Flask")
            if "fastapi" in repo_info.get("description", "").lower():
                detection["frameworks"].append("FastAPI")
                
        elif primary_lang == "JavaScript":
            detection["project_types"].append("Node.js")
            detection["setup_files"].extend(["package.json", "yarn.lock", "package-lock.json"])
            detection["potential_commands"].extend([
                "npm install",
                "yarn install",
                "npm run build",
                "npm start"
            ])
            detection["package_managers"].extend(["npm", "yarn"])
            
            # Check for JavaScript frameworks
            topics = repo_info.get("topics", [])
            if "react" in topics:
                detection["frameworks"].append("React")
            if "vue" in topics:
                detection["frameworks"].append("Vue.js")
            if "angular" in topics:
                detection["frameworks"].append("Angular")
            if "next" in topics or "nextjs" in topics:
                detection["frameworks"].append("Next.js")
                
        elif primary_lang == "TypeScript":
            detection["project_types"].append("TypeScript")
            detection["setup_files"].extend(["package.json", "tsconfig.json", "yarn.lock"])
            detection["potential_commands"].extend([
                "npm install",
                "npm run build",
                "tsc"
            ])
            detection["package_managers"].extend(["npm", "yarn"])
            
        elif primary_lang in ["Go", "Rust", "C++", "C", "Java"]:
            detection["project_types"].append(primary_lang)
            if primary_lang == "Go":
                detection["setup_files"].extend(["go.mod", "go.sum"])
                detection["potential_commands"].extend(["go mod download", "go build"])
            elif primary_lang == "Rust":
                detection["setup_files"].append("Cargo.toml")
                detection["potential_commands"].extend(["cargo build", "cargo run"])
            elif primary_lang == "Java":
                detection["setup_files"].extend(["pom.xml", "build.gradle"])
                detection["potential_commands"].extend(["mvn install", "gradle build"])
        
        # Check for containerization
        if "docker" in repo_info.get("topics", []):
            detection["project_types"].append("Dockerized")
            detection["setup_files"].extend(["Dockerfile", "docker-compose.yml"])
            detection["potential_commands"].extend([
                "docker build -t repo-name .",
                "docker-compose up"
            ])
        
        return detection
    
    async def validate_clone_request(self, github_url: str, options: Dict[str, Any] = None) -> Dict[str, Any]:
        """Validate repository and return clone requirements"""
        repo_info = await self.get_repository_info(github_url)
        project_detection = await self.detect_project_type(repo_info)
        
        # Determine local path
        repo_name = repo_info["name"]
        local_path = self.repos_dir / repo_name
        
        # Handle name conflicts
        original_name = repo_name
        counter = 1
        while local_path.exists():
            repo_name = f"{original_name}_{counter}"
            local_path = self.repos_dir / repo_name
            counter += 1
        
        validation = {
            "repo_info": repo_info,
            "project_detection": project_detection,
            "local_path": str(local_path),
            "repo_name": repo_name,
            "estimated_size": f"{repo_info['size']} KB" if repo_info['size'] else "Unknown",
            "already_exists": False,
            "warnings": [],
            "recommendations": [],
            "setup_plan": []
        }
        
        # Add warnings
        if repo_info["archived"]:
            validation["warnings"].append("Repository is archived (read-only)")
        if repo_info["disabled"]:
            validation["warnings"].append("Repository has been disabled")
        if repo_info["private"]:
            validation["warnings"].append("Private repository - requires authentication")
        if repo_info["size"] > 100000:  # > 100MB
            validation["warnings"].append("Large repository - clone may take significant time")
            
        # Add recommendations
        if project_detection["frameworks"]:
            validation["recommendations"].append(f"Detected frameworks: {', '.join(project_detection['frameworks'])}")
        if project_detection["package_managers"]:
            validation["recommendations"].append(f"Package managers: {', '.join(project_detection['package_managers'])}")
            
        # Create setup plan
        if project_detection["setup_files"]:
            validation["setup_plan"].append("Scan for setup files: " + ", ".join(project_detection["setup_files"]))
        if project_detection["potential_commands"]:
            validation["setup_plan"].append("Potential setup commands: " + ", ".join(project_detection["potential_commands"][:3]))
        validation["setup_plan"].append("Generate project analysis report")
        
        return validation
    
    async def start_clone(self, github_url: str, options: Dict[str, Any] = None) -> str:
        """Start repository clone with progress tracking"""
        validation = await self.validate_clone_request(github_url, options)
        
        clone_id = hashlib.md5(f"{github_url}_{datetime.now().isoformat()}".encode()).hexdigest()[:16]
        
        # Initialize clone tracking
        self.active_clones[clone_id] = {
            "github_url": github_url,
            "repo_name": validation["repo_name"],
            "local_path": validation["local_path"],
            "status": "initializing",
            "progress": 0,
            "started_at": datetime.now().isoformat(),
            "repo_info": validation["repo_info"],
            "project_detection": validation["project_detection"],
            "setup_results": {},
            "error": None,
            "completed_at": None
        }
        
        # Start clone in background
        asyncio.create_task(self._perform_clone(clone_id, github_url, options or {}))
        
        return clone_id
    
    async def _perform_clone(self, clone_id: str, github_url: str, options: Dict[str, Any]):
        """Perform the actual repository clone"""
        try:
            clone_info = self.active_clones[clone_id]
            repo_info = clone_info["repo_info"]
            local_path = Path(clone_info["local_path"])
            
            # Update status
            clone_info["status"] = "cloning"
            clone_info["progress"] = 20
            
            # Prepare git clone command
            clone_url = repo_info["clone_url"]
            git_cmd = ["git", "clone", clone_url, str(local_path)]
            
            # Add optional parameters
            if options.get("depth"):
                git_cmd.extend(["--depth", str(options["depth"])])
            if options.get("branch"):
                git_cmd.extend(["--branch", options["branch"]])
            if options.get("single_branch"):
                git_cmd.append("--single-branch")
                
            # Execute git clone
            process = await asyncio.create_subprocess_exec(
                *git_cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=str(self.repos_dir)
            )
            
            stdout, stderr = await process.communicate()
            
            if process.returncode != 0:
                raise Exception(f"Git clone failed: {stderr.decode()}")
            
            # Update progress
            clone_info["progress"] = 60
            clone_info["status"] = "post-setup"
            
            # Perform post-clone setup
            setup_results = await self._perform_post_clone_setup(clone_id, local_path)
            clone_info["setup_results"] = setup_results
            
            # Update completion
            clone_info["status"] = "completed"
            clone_info["progress"] = 100
            clone_info["completed_at"] = datetime.now().isoformat()
            
            # Update registry
            await self._update_clones_registry(clone_id, clone_info)
            
        except Exception as e:
            # Update error status
            clone_info["status"] = "failed"
            clone_info["error"] = str(e)
            print(f"Clone failed for {github_url}: {e}")
    
    async def _perform_post_clone_setup(self, clone_id: str, local_path: Path) -> Dict[str, Any]:
        """Perform post-clone setup and analysis"""
        clone_info = self.active_clones[clone_id]
        project_detection = clone_info["project_detection"]
        
        setup_results = {
            "files_found": [],
            "commands_executed": [],
            "license_info": None,
            "readme_analysis": None,
            "security_scan": [],
            "dependencies_found": []
        }
        
        # Scan for setup files
        setup_files = project_detection["setup_files"]
        for file_name in setup_files:
            file_path = local_path / file_name
            if file_path.exists():
                setup_results["files_found"].append({
                    "name": file_name,
                    "path": str(file_path),
                    "size": file_path.stat().st_size
                })
        
        # Check for license
        for license_file in ["LICENSE", "LICENSE.txt", "LICENSE.md", "COPYING"]:
            license_path = local_path / license_file
            if license_path.exists():
                try:
                    async with aiofiles.open(license_path, 'r', encoding='utf-8') as f:
                        license_content = await f.read()
                        setup_results["license_info"] = {
                            "file": license_file,
                            "content_preview": license_content[:200] + "..." if len(license_content) > 200 else license_content
                        }
                        break
                except:
                    pass
        
        # Analyze README
        for readme_file in ["README.md", "README.txt", "README.rst", "README"]:
            readme_path = local_path / readme_file
            if readme_path.exists():
                try:
                    async with aiofiles.open(readme_path, 'r', encoding='utf-8') as f:
                        readme_content = await f.read()
                        setup_results["readme_analysis"] = {
                            "file": readme_file,
                            "length": len(readme_content),
                            "has_installation_section": "install" in readme_content.lower(),
                            "has_usage_section": "usage" in readme_content.lower() or "example" in readme_content.lower(),
                            "content_preview": readme_content[:300] + "..." if len(readme_content) > 300 else readme_content
                        }
                        break
                except:
                    pass
        
        # Scan for security issues (basic checks)
        security_issues = []
        
        # Check for exposed secrets
        for pattern_file in [".env", ".env.local", "config.json", "secrets.json"]:
            if (local_path / pattern_file).exists():
                security_issues.append(f"Potential sensitive file found: {pattern_file}")
        
        # Check for executable files
        try:
            for file_path in local_path.rglob("*"):
                if file_path.is_file() and os.access(file_path, os.X_OK):
                    if file_path.suffix in [".sh", ".bat", ".ps1"]:
                        security_issues.append(f"Executable script found: {file_path.name}")
        except:
            pass
        
        setup_results["security_scan"] = security_issues
        
        # Parse dependencies
        await self._parse_dependencies(local_path, setup_results)
        
        # Generate project analysis
        await self._generate_project_analysis(local_path, clone_info, setup_results)
        
        return setup_results
    
    async def _parse_dependencies(self, local_path: Path, setup_results: Dict[str, Any]):
        """Parse project dependencies from various files"""
        dependencies = []
        
        # Python dependencies
        requirements_file = local_path / "requirements.txt"
        if requirements_file.exists():
            try:
                async with aiofiles.open(requirements_file, 'r') as f:
                    content = await f.read()
                    deps = [line.strip() for line in content.split('\n') if line.strip() and not line.startswith('#')]
                    dependencies.extend([{"type": "python", "name": dep} for dep in deps[:10]])  # Limit to first 10
            except:
                pass
        
        # Node.js dependencies
        package_file = local_path / "package.json"
        if package_file.exists():
            try:
                async with aiofiles.open(package_file, 'r') as f:
                    content = await f.read()
                    package_data = json.loads(content)
                    if "dependencies" in package_data:
                        deps = list(package_data["dependencies"].keys())[:10]  # Limit to first 10
                        dependencies.extend([{"type": "npm", "name": dep} for dep in deps])
            except:
                pass
        
        setup_results["dependencies_found"] = dependencies
    
    async def _generate_project_analysis(self, local_path: Path, clone_info: Dict[str, Any], setup_results: Dict[str, Any]):
        """Generate comprehensive project analysis report"""
        analysis_content = f"""# Project Analysis Report
Generated by AI Orchestrator Repository Cloner
Repository: {clone_info['repo_info']['full_name']}
Cloned at: {clone_info['started_at']}

## Repository Information
- **Name**: {clone_info['repo_info']['name']}
- **Owner**: {clone_info['repo_info']['owner']}
- **Description**: {clone_info['repo_info']['description']}
- **Language**: {clone_info['repo_info']['language']}
- **Stars**: {clone_info['repo_info']['stars']}
- **Forks**: {clone_info['repo_info']['forks']}
- **License**: {clone_info['repo_info']['license'] or 'Not specified'}

## Project Detection
- **Primary Language**: {clone_info['project_detection']['primary_language']}
- **Project Types**: {', '.join(clone_info['project_detection']['project_types'])}
- **Frameworks**: {', '.join(clone_info['project_detection']['frameworks']) or 'None detected'}
- **Package Managers**: {', '.join(clone_info['project_detection']['package_managers']) or 'None detected'}

## Setup Files Found
{chr(10).join([f"- {f['name']} ({f['size']} bytes)" for f in setup_results['files_found']]) or '- None found'}

## Dependencies
{chr(10).join([f"- {d['name']} ({d['type']})" for d in setup_results['dependencies_found'][:10]]) or '- None found'}

## Security Notes
{chr(10).join([f"- ⚠️ {issue}" for issue in setup_results['security_scan']]) or '- No issues detected'}

## Recommended Next Steps
{chr(10).join([f"- {step}" for step in clone_info['project_detection']['potential_commands'][:5]])}

## Files Structure
```
{clone_info['repo_info']['name']}/
├── {setup_results.get('readme_analysis', {}).get('file', 'README.md')} (if exists)
├── {setup_results.get('license_info', {}).get('file', 'LICENSE')} (if exists)
└── ...
```

Generated on: {datetime.now().isoformat()}
"""
        
        analysis_path = local_path / "PROJECT_ANALYSIS.md"
        async with aiofiles.open(analysis_path, 'w') as f:
            await f.write(analysis_content)
    
    async def _update_clones_registry(self, clone_id: str, clone_info: Dict[str, Any]):
        """Update the clones registry with completed clone"""
        registry = {}
        
        # Load existing registry
        if self.clones_registry.exists():
            async with aiofiles.open(self.clones_registry, 'r') as f:
                content = await f.read()
                try:
                    registry = json.loads(content)
                except:
                    registry = {}
        
        # Add clone record
        registry[clone_id] = {
            "repo_name": clone_info["repo_name"],
            "github_url": clone_info["github_url"],
            "local_path": clone_info["local_path"],
            "cloned_at": clone_info["completed_at"],
            "status": clone_info["status"],
            "repo_info": clone_info["repo_info"]
        }
        
        # Save registry
        async with aiofiles.open(self.clones_registry, 'w') as f:
            await f.write(json.dumps(registry, indent=2))
    
    async def get_clone_status(self, clone_id: str) -> Dict[str, Any]:
        """Get current clone status"""
        if clone_id not in self.active_clones:
            raise ValueError("Clone ID not found")
        
        return self.active_clones[clone_id].copy()
    
    async def list_clones(self) -> List[Dict[str, Any]]:
        """List all clones (active and completed)"""
        clones = []
        
        # Add active clones
        for clone_id, info in self.active_clones.items():
            clones.append({
                "clone_id": clone_id,
                "type": "active",
                **info
            })
        
        # Add completed clones from registry
        if self.clones_registry.exists():
            async with aiofiles.open(self.clones_registry, 'r') as f:
                content = await f.read()
                try:
                    registry = json.loads(content)
                    for clone_id, info in registry.items():
                        if clone_id not in self.active_clones:
                            clones.append({
                                "clone_id": clone_id,
                                "type": "completed",
                                **info
                            })
                except:
                    pass
        
        return clones
    
    async def get_local_repositories(self) -> List[Dict[str, Any]]:
        """Get list of locally cloned repositories"""
        repos = []
        
        for repo_dir in self.repos_dir.iterdir():
            if repo_dir.is_dir() and repo_dir.name != "clones_registry.json":
                repo_info = {
                    "name": repo_dir.name,
                    "path": str(repo_dir),
                    "size": self._get_dir_size(repo_dir),
                    "files": len(list(repo_dir.iterdir())),
                    "has_git": (repo_dir / ".git").exists(),
                    "has_analysis": (repo_dir / "PROJECT_ANALYSIS.md").exists(),
                    "modified": datetime.fromtimestamp(repo_dir.stat().st_mtime).isoformat()
                }
                repos.append(repo_info)
        
        return sorted(repos, key=lambda x: x["modified"], reverse=True)
    
    def _get_dir_size(self, path: Path) -> str:
        """Get human-readable directory size"""
        total_size = 0
        try:
            for file_path in path.rglob('*'):
                if file_path.is_file():
                    total_size += file_path.stat().st_size
        except:
            return "Unknown"
        
        # Convert to human readable
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if total_size < 1024.0:
                return f"{total_size:.1f} {unit}"
            total_size /= 1024.0
        return f"{total_size:.1f} PB"
