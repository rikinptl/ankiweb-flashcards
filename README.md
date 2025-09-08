# AnkiWeb Flashcard Automation

A web-based automation tool that automatically creates flashcards on AnkiWeb using Selenium WebDriver.

## Features

- ✅ **Automatic Login**: Automatically logs into AnkiWeb with hardcoded credentials
- ✅ **Deck Selection**: Automatically selects the specified deck from dropdown
- ✅ **Fast Flashcard Creation**: Uses JavaScript for faster field filling and button clicking
- ✅ **Professional UI**: Modern, high-class web interface with animations and notifications
- ✅ **Real-time Logs**: Live status updates with color-coded progress tracking
- ✅ **Copy-Paste JSON**: Direct JSON input without file uploads
- ✅ **Responsive Design**: Works perfectly on desktop and mobile devices
- ✅ **Interactive Elements**: Hover effects, smooth animations, and professional styling

## Quick Start

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Start the Web Server**:
   ```bash
   python3 web_gui.py
   ```

3. **Open Browser**: Go to `http://localhost:8080`

4. **Use the Tool**:
   - Copy-paste your JSON data in the textarea
   - Click "Start Automation"
   - Watch the real-time progress logs

## JSON Format

```json
{
  "deck_name": "My Study Deck",
  "flashcards": [
    {
      "front": "What is the capital of Japan?",
      "back": "Tokyo"
    },
    {
      "front": "Who wrote 'Romeo and Juliet'?",
      "back": "William Shakespeare"
    }
  ]
}
```

## Files

- `web_gui.py` - Main web application with automation logic
- `flashcards.json` - Example flashcard data
- `example_flashcards.json` - Additional example data
- `requirements.txt` - Python dependencies
- `README.md` - This file

## How It Works

1. **Professional Interface**: Modern web UI with gradient backgrounds, animations, and professional styling
2. **Automatic Login**: Logs into AnkiWeb using hardcoded credentials seamlessly
3. **Smart Navigation**: Navigates to the flashcard creation page with visual feedback
4. **Intelligent Deck Selection**: Automatically selects the specified deck from dropdown
5. **High-Speed Flashcard Creation**: 
   - Uses JavaScript for ultra-fast field filling
   - Color-coded real-time logs with timestamps
   - Professional notifications for success/error states
   - Smooth animations and hover effects
6. **Completion**: Shows detailed success statistics with professional styling

## Performance Optimizations

- **JavaScript Field Filling**: Uses `innerHTML` for faster text input
- **JavaScript Button Clicking**: Direct DOM manipulation for faster clicks
- **Reduced Sleep Times**: Minimal delays for faster execution
- **Chrome Optimizations**: Disabled images, extensions, and plugins

## Success Rate

The automation typically achieves **100% success rate** with proper internet connection and valid AnkiWeb credentials.

## Troubleshooting

- **Login Issues**: Check that credentials are correct in `web_gui.py`
- **Add Button Not Found**: The tool includes robust debugging to identify available buttons
- **Deck Selection**: Ensure the deck name exists in your AnkiWeb account
- **Network Issues**: Check internet connection and AnkiWeb availability

## Security Note

Credentials are hardcoded in the application. For production use, consider using environment variables or a configuration file.