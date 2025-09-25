# UX Features Documentation

This document describes the new UX features added to the NotebookLM Local application.

## 📋 Copy-to-Clipboard Functionality

AI responses now include a copy button that allows users to easily copy the response text to their clipboard.

### Features:
- Click the "📋 Copy" button next to any AI response to copy its content
- Visual feedback when text is copied (button changes to "✓" temporarily)
- Works with formatted text, code snippets, and all response content

## 📝 Enhanced Markdown Rendering

AI responses are now rendered with improved Markdown support and visual enhancements.

### Features:
- Better formatting for headers, lists, code blocks, and links
- Consistent styling that matches the application theme
- Responsive design that works on all screen sizes

## 📤 Feedback Collection

Users can now easily send feedback directly from the application.

### Features:
- Access the feedback form through the sidebar
- Choose feedback type (Bug Report, Feature Request, General Feedback)
- Option to include recent application logs for debugging
- Automatically collects system information (OS, Python version, app version)
- Opens a pre-filled GitHub issue when submitted

## 🔍 Update Checking (Opt-in)

The application can check for updates from the GitHub repository.

### Features:
- Opt-in functionality (disabled by default for privacy)
- Notification when a new version is available
- Link to release notes on GitHub
- Does not automatically update - only notifies users

## 🆕 Changelog Modal

Displays what's new when the application version changes.

### Features:
- Automatically shows on first launch of a new version
- Highlights new features and improvements
- Easy dismiss option
- Remembers which version was last seen

## Usage Instructions

### Copy Functionality
1. Ask a question in the chat
2. Find the "📋 Copy" button below the AI response
3. Click to copy the response to your clipboard

### Sending Feedback
1. Open the sidebar
2. Expand the "📤 Send Feedback" section
3. Fill in the feedback form
4. Click "Submit Feedback"
5. Follow the link to open a GitHub issue

### Update Checking
1. Open the sidebar
2. Find the "Check for updates" checkbox
3. Enable to receive notifications about new versions
4. Disable at any time to stop checking

### Changelog Viewing
1. The changelog automatically appears when the version changes
2. Click "Dismiss" to close the modal
3. The modal will not appear again for the same version

## Technical Implementation

The features are implemented in `src/ux_utils.py` and integrated throughout the application:

- `copy_button()`: Creates copy-to-clipboard buttons
- `render_markdown_with_copy()`: Renders markdown with copy functionality
- `send_feedback()`: Manages the feedback form
- `check_for_updates()`: Checks GitHub for new releases
- `display_changelog_modal()`: Shows version change information

All features are designed to be lightweight and non-disruptive to the user experience.