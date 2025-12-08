# Video Learning Companion

AI-powered tool that lets you ask questions about YouTube videos. Built with Flask, Claude API, and OpenCV.

## Features
- ✅ Downloads YouTube videos (yt-dlp)
- ✅ Extracts keyframes with user defined granularity (OpenCV)
- ✅ Gets transcripts when available (youtube-transcript-api)
- ✅ Answers questions using Claude's vision API
- ✅ Works with or without transcripts (analyzes frames directly)

## Demo
![Working Demo](Screenshot.png)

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


## Cost Considerations

Frame extraction modes:
- **Quick Overview** (30s intervals): ~10-15 frames, ~$0.01-0.02 per video
- **Detailed Analysis** (10s intervals): ~30-50 frames, ~$0.03-0.05 per video
- **Frame-by-frame** (5s intervals): ~60-100 frames, ~$0.06-0.10 per video

*Costs based on Claude Sonnet 4 pricing. Actual costs vary by video length and transcript size.*

## Current Status
Working prototype. Can process videos and answer questions using Claude's multimodal capabilities.

## Next Steps
- Add frame timestamp references in answers
- Support for longer videos with better frame sampling
- Deploy to production

## Known Issues
 - Token usage scales with video length - need smarter frame sampling."