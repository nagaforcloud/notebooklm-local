#!/bin/bash

# Script to initialize a Git repository and push code to a new GitHub repository
# Usage: ./setup_github_repo.sh <github_username> <repository_name>

# Check if correct number of arguments provided
if [ $# -ne 2 ]; then
    echo "Usage: $0 <github_username> <repository_name>"
    echo "Example: $0 yourusername notebooklm-local"
    exit 1
fi

GITHUB_USERNAME=$1
REPO_NAME=$2
REPO_URL="https://github.com/$GITHUB_USERNAME/$REPO_NAME.git"

echo "Setting up Git repository and pushing to GitHub..."
echo "GitHub Username: $GITHUB_USERNAME"
echo "Repository Name: $REPO_NAME"
echo ""

# Check if we're in the right directory
if [ ! -f "main.py" ] || [ ! -f "requirements.txt" ] || [ ! -d "src" ]; then
    echo "Error: This doesn't look like the NotebookLM-local project directory."
    echo "Please run this script from the project root directory."
    exit 1
fi

# Initialize Git repository
echo "Initializing Git repository..."
git init

# Add all files
echo "Adding files to repository..."
git add .

# Make initial commit
echo "Making initial commit..."
git commit -m "Initial commit: NotebookLM-Local project"

# Add remote origin
echo "Adding remote repository..."
git remote add origin $REPO_URL

# Check if GitHub CLI is installed
if command -v gh &> /dev/null; then
    echo "GitHub CLI detected. You can use 'gh repo create' to create the repository."
    echo "Or you can create it manually at https://github.com/new"
else
    echo "Please create a new repository on GitHub at: https://github.com/new"
    echo "Use the following details:"
    echo "  Repository name: $REPO_NAME"
    echo "  Public or Private: Your choice"
    echo "  DO NOT initialize with README, .gitignore, or license"
fi

echo ""
echo "After creating the repository on GitHub, run the following commands:"
echo ""
echo "  git push -u origin main"
echo ""
echo "Setup complete! Follow the instructions above to finish."
