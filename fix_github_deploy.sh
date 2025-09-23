#!/bin/bash

# Script to fix and complete GitHub deployment
# Usage: ./fix_github_deploy.sh <github_username> <repository_name> [private|public]

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[STATUS]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if correct number of arguments provided
if [ $# -lt 2 ] || [ $# -gt 3 ]; then
    echo "Usage: $0 <github_username> <repository_name> [private|public]"
    echo "Example: $0 yourusername notebooklm-local public"
    exit 1
fi

GITHUB_USERNAME=$1
REPO_NAME=$2
VISIBILITY=${3:-public}

# Validate visibility parameter
if [ "$VISIBILITY" != "private" ] && [ "$VISIBILITY" != "public" ]; then
    print_error "Visibility must be either 'private' or 'public'"
    exit 1
fi

REPO_URL="https://github.com/$GITHUB_USERNAME/$REPO_NAME.git"

print_status "Fixing GitHub deployment..."
print_status "GitHub Username: $GITHUB_USERNAME"
print_status "Repository Name: $REPO_NAME"
print_status "Visibility: $VISIBILITY"
echo ""

# Check if we're in the right directory
if [ ! -f "main.py" ] || [ ! -f "requirements.txt" ] || [ ! -d "src" ]; then
    print_error "This doesn't look like the NotebookLM-local project directory."
    print_error "Please run this script from the project root directory."
    exit 1
fi

# Check the current state of the repository
print_status "Checking repository status..."
git status

# Check current branch
CURRENT_BRANCH=$(git rev-parse --abbrev-ref HEAD 2>/dev/null)
print_status "Current branch: $CURRENT_BRANCH"

# If no branch or detached HEAD, create and switch to main
if [ -z "$CURRENT_BRANCH" ] || [ "$CURRENT_BRANCH" = "HEAD" ]; then
    print_warning "No current branch found. Creating 'main' branch..."
    git checkout -b main
    if [ $? -ne 0 ]; then
        print_error "Failed to create 'main' branch."
        exit 1
    fi
    CURRENT_BRANCH="main"
fi

# If branch is not main, rename it to main
if [ "$CURRENT_BRANCH" != "main" ]; then
    print_warning "Current branch is '$CURRENT_BRANCH'. Renaming to 'main'..."
    git branch -m $CURRENT_BRANCH main
    if [ $? -ne 0 ]; then
        print_warning "Failed to rename branch. Creating new 'main' branch..."
        git checkout -b main
        if [ $? -ne 0 ]; then
            print_error "Failed to create 'main' branch."
            exit 1
        fi
    fi
fi

# Check if there are any commits
if [ -z "$(git log --oneline -1 2>/dev/null)" ]; then
    print_warning "No commits found. Adding files and creating initial commit..."
    git add .
    if [ $? -ne 0 ]; then
        print_error "Failed to add files to repository."
        exit 1
    fi
    
    git commit -m "Initial commit: NotebookLM-Local project"
    if [ $? -ne 0 ]; then
        print_error "Failed to make initial commit."
        exit 1
    fi
else
    print_status "Repository has commits. Adding any new files..."
    git add .
    # Check if there are changes to commit
    if ! git diff --cached --quiet; then
        git commit -m "Update: NotebookLM-Local project"
        if [ $? -ne 0 ]; then
            print_warning "Failed to commit updates."
        else
            print_success "Committed updates."
        fi
    else
        print_status "No new changes to commit."
    fi
fi

# Update remote origin
print_status "Setting remote origin to $REPO_URL..."
git remote set-url origin $REPO_URL
if [ $? -ne 0 ]; then
    print_status "Adding remote origin..."
    git remote add origin $REPO_URL
    if [ $? -ne 0 ]; then
        print_error "Failed to set remote origin."
        exit 1
    fi
fi

# Set upstream branch
print_status "Setting upstream branch..."
git branch --set-upstream-to=origin/main main 2>/dev/null

# Try to pull first (in case there's anything on GitHub)
print_status "Pulling from GitHub (if anything exists)..."
git pull --allow-unrelated-histories origin main 2>/dev/null

# Try to push
print_status "Pushing code to GitHub..."
git push -u origin main

if [ $? -eq 0 ]; then
    print_success "Code successfully pushed to GitHub!"
    print_status "Your repository is now available at: $REPO_URL"
else
    print_error "Failed to push code to GitHub."
    print_status "Manual steps to try:"
    echo "  1. git push -u origin main"
    echo "  2. If that fails, try: git push -f -u origin main (WARNING: This will overwrite remote history)"
    echo "  3. If you still have issues, check your GitHub credentials"
fi

echo ""
print_success "Deployment fix attempt complete!"
print_status "Repository URL: $REPO_URL"