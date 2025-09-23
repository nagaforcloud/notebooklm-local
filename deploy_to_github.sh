#!/bin/bash

# Script to initialize a Git repository and push code to a new GitHub repository
# Usage: ./deploy_to_github.sh <github_username> <repository_name> [private|public]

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
    echo "If visibility is not specified, repository will be public by default"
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

print_status "Setting up Git repository and pushing to GitHub..."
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

# Check if git is installed
if ! command -v git &> /dev/null; then
    print_error "Git is not installed. Please install Git and try again."
    exit 1
fi

# Check if repository already exists
if [ -d ".git" ]; then
    print_warning "Git repository already initialized."
else
    # Initialize Git repository
    print_status "Initializing Git repository..."
    git init
    if [ $? -ne 0 ]; then
        print_error "Failed to initialize Git repository."
        exit 1
    fi
fi

# Check if there are any commits
if [ -z "$(git log --oneline -1 2>/dev/null)" ]; then
    # Add all files
    print_status "Adding files to repository..."
    git add .
    if [ $? -ne 0 ]; then
        print_error "Failed to add files to repository."
        exit 1
    fi

    # Make initial commit
    print_status "Making initial commit..."
    git commit -m "Initial commit: NotebookLM-Local project"
    if [ $? -ne 0 ]; then
        print_error "Failed to make initial commit."
        exit 1
    fi
else
    print_warning "Repository already has commits. Skipping add/commit."
fi

# Check if remote origin already exists
if git remote get-url origin &> /dev/null; then
    CURRENT_ORIGIN=$(git remote get-url origin)
    if [ "$CURRENT_ORIGIN" = "$REPO_URL" ]; then
        print_warning "Remote origin already set to $REPO_URL"
    else
        print_warning "Remote origin already exists with different URL: $CURRENT_ORIGIN"
        print_warning "Updating remote origin to $REPO_URL"
        git remote set-url origin $REPO_URL
    fi
else
    # Add remote origin
    print_status "Adding remote repository..."
    git remote add origin $REPO_URL
    if [ $? -ne 0 ]; then
        print_error "Failed to add remote repository."
        exit 1
    fi
fi

# Check if GitHub CLI is installed
if command -v gh &> /dev/null; then
    print_success "GitHub CLI detected."
    
    # Check if repository already exists on GitHub
    if gh repo view $GITHUB_USERNAME/$REPO_NAME &> /dev/null; then
        print_warning "Repository $REPO_NAME already exists on GitHub."
    else
        print_status "Creating repository on GitHub..."
        if [ "$VISIBILITY" = "private" ]; then
            gh repo create $REPO_NAME --private --source=. --remote=origin
        else
            gh repo create $REPO_NAME --public --source=. --remote=origin
        fi
        
        if [ $? -ne 0 ]; then
            print_error "Failed to create repository on GitHub."
            print_warning "You may need to create it manually at https://github.com/new"
        else
            print_success "Repository created successfully on GitHub!"
        fi
    fi
else
    print_warning "GitHub CLI not found. You'll need to create the repository manually."
    print_status "Please create a new repository on GitHub at: https://github.com/new"
    print_status "Use the following details:"
    print_status "  Repository name: $REPO_NAME"
    print_status "  Visibility: $VISIBILITY"
    print_status "  DO NOT initialize with README, .gitignore, or license"
fi

echo ""
print_status "Pushing code to GitHub..."
git push -u origin main

if [ $? -eq 0 ]; then
    print_success "Code successfully pushed to GitHub!"
    print_status "Your repository is now available at: $REPO_URL"
else
    print_error "Failed to push code to GitHub."
    print_status "Try running: git push -u origin main"
fi

echo ""
print_success "Deployment complete!"
print_status "Repository URL: $REPO_URL"
