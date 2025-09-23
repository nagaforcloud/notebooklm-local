# GitHub Deployment Instructions

This directory contains two scripts to help you deploy your NotebookLM-Local project to GitHub:

## 1. deploy_to_github.sh (Recommended)

This is a comprehensive script that:
- Initializes a Git repository (if not already done)
- Creates a commit with all your files
- Creates a new repository on GitHub (if GitHub CLI is installed)
- Pushes your code to GitHub

### Usage:

```bash
./deploy_to_github.sh <github_username> <repository_name> [private|public]
```

### Examples:

```bash
# Create a public repository
./deploy_to_github.sh yourusername notebooklm-local public

# Create a private repository
./deploy_to_github.sh yourusername notebooklm-local private

# Default is public
./deploy_to_github.sh yourusername notebooklm-local
```

### Requirements:

1. Git must be installed
2. (Optional) GitHub CLI (gh) for automatic repository creation

If GitHub CLI is not installed, you'll need to create the repository manually on GitHub.

## 2. setup_github_repo.sh (Alternative)

This is a simpler script that:
- Initializes a Git repository
- Creates a commit with all your files
- Sets up the remote origin
- Provides instructions for manual repository creation

### Usage:

```bash
./setup_github_repo.sh <github_username> <repository_name>
```

## Manual Steps (if scripts don't work):

1. Initialize Git repository:
   ```bash
   git init
   ```

2. Add files:
   ```bash
   git add .
   ```

3. Commit:
   ```bash
   git commit -m "Initial commit: NotebookLM-Local project"
   ```

4. Create repository on GitHub at https://github.com/new

5. Add remote and push:
   ```bash
   git remote add origin https://github.com/<yourusername>/<repository_name>.git
   git branch -M main
   git push -u origin main
   ```

## Prerequisites:

- Git installed on your system
- GitHub account
- (Optional) GitHub CLI installed for automatic repository creation

## Notes:

- The `.gitignore` file is already configured to exclude sensitive files and directories
- Model files (`.gguf`) are excluded from the repository as they are too large
- User data directories (`notebooks/`, `uploads/`, `summaries/`) are excluded
- Make sure to never commit API keys or sensitive information