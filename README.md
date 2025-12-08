# Video Learning Companion

AI-powered tool that lets you ask questions about YouTube videos. Built with Flask, Claude API, and OpenCV.

## Features
- ✅ Downloads YouTube videos (yt-dlp)
- ✅ Extracts keyframes every 10 seconds (OpenCV)
- ✅ Gets transcripts when available (youtube-transcript-api)
- ✅ Answers questions using Claude's vision API
- ✅ Works with or without transcripts (analyzes frames directly)

## Demo
![Working Demo](screenshot.png)

## Setup

1. Clone and install dependencies:
```bash
python -m venv venv
source venv/bin/activate
pip install -r backend/requirements.txt
```

2. Add your Anthropic API key:
```bash
echo "ANTHROPIC_API_KEY=your-key-here" > backend/.env
```

3. Run the Flask API:
```bash
cd backend
python app.py
```

4. Open `frontend/index.html` in your browser

## Usage
1. Paste any YouTube URL
2. Click "Process Video"
3. Ask questions about the content
4. Get AI-powered answers with specific details

## Current Status
Working prototype. Can process videos and answer questions using Claude's multimodal capabilities.

## Next Steps
- Add frame timestamp references in answers
- Support for longer videos with better frame sampling
- Deploy to production