# Ankiweb.net Automation Script

This script automates navigation to Ankiweb.net/decks and clicks a specific button using the provided XPath.

## Prerequisites

1. **Python 3.7+** installed on your system
2. **Google Chrome** browser installed
3. **pip** package manager

## Installation

1. Install the required dependencies:
```bash
pip install -r requirements.txt
```

## Usage

Run the automation script:
```bash
python ankiweb_automation.py
```

## What the script does

1. Sets up a Chrome WebDriver with appropriate options
2. Navigates to `https://ankiweb.net/decks`
3. Waits for the page to load
4. Looks for the button with XPath: `/html/body/div/main/div[1]/div[1]/button`
5. Clicks the button when found
6. Provides detailed feedback and error handling

## Features

- **Automatic ChromeDriver management** using webdriver-manager
- **Robust error handling** with helpful error messages
- **Alternative element detection** if the primary XPath fails
- **Configurable options** (can run headless if needed)
- **Detailed logging** of the automation process

## Troubleshooting

If the script fails:

1. **Button not found**: The page structure may have changed, or you may need to log in first
2. **ChromeDriver issues**: The script will automatically download the appropriate ChromeDriver
3. **Permission errors**: Make sure you have the necessary permissions to run Chrome

## Customization

You can modify the script to:
- Run in headless mode (uncomment the headless option)
- Change the wait timeout
- Add additional actions after clicking the button
- Modify the XPath if the page structure changes
