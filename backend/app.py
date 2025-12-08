from flask import Flask, request, jsonify
from video_processor import VideoProcessor
import cv2
import base64
import os
from anthropic import Anthropic

from dotenv import load_dotenv
load_dotenv()

# Load API key
api_key = os.getenv('ANTHROPIC_API_KEY')
if not api_key:
    raise ValueError("ANTHROPIC_API_KEY not set")

client = Anthropic(api_key=api_key)

app = Flask(__name__)
processor = VideoProcessor()

@app.route('/process-video', methods=['POST'])
def process_video():
    data = request.get_json()
    url = data.get('url')
    
    if not url:
        return jsonify({'error': 'No URL provided'}), 400
    
    try:
        # Download video
        video_path, info = processor.download_video(url)
        
        # Extract frames
        frames = processor.extract_frames(video_path, interval_seconds=10)
        
        # Encode frames as base64
        encoded_frames = []
        for frame_data in frames:
            _, buffer = cv2.imencode('.jpg', frame_data['frame'])
            b64_frame = base64.b64encode(buffer).decode('utf-8')
            encoded_frames.append({
                'timestamp': frame_data['timestamp'],
                'image_base64': b64_frame
            })
        
        # Get transcript
        transcript = processor.get_transcript(url)
        
        return jsonify({
            'video_id': info['id'],
            'title': info['title'],
            'frames': encoded_frames,
            'transcript': transcript
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/ask-question', methods=['POST'])
def ask_question():
    data = request.get_json()
    video_id = data.get('video_id')
    question = data.get('question')
    
    if not video_id or not question:
        return jsonify({'error': 'video_id and question required'}), 400
    
    try:
        # Load video and extract data
        video_path = processor.output_dir / f"{video_id}.mp4"
        if not video_path.exists():
            return jsonify({'error': 'Video not found. Process it first with /process-video'}), 404
        
        # Extract frames and transcript
        frames = processor.extract_frames(str(video_path), interval_seconds=10)
        transcript_data = processor.get_transcript(f"https://www.youtube.com/watch?v={video_id}")
        
        # Build message content for Claude
        content = [{"type": "text", "text": f"Question about this video: {question}\n\nTranscript:\n"}]
        
        # Add transcript - use dot notation for objects
        if transcript_data:
            for segment in transcript_data:
                content[0]["text"] += f"[{segment.start:.1f}s] {segment.text}\n"
        
        # Add frames as images
        for frame_data in frames[:10]:  # Limit to first 10 frames
            _, buffer = cv2.imencode('.jpg', frame_data['frame'])
            b64_frame = base64.b64encode(buffer).decode('utf-8')
            content.append({
                "type": "image",
                "source": {
                    "type": "base64",
                    "media_type": "image/jpeg",
                    "data": b64_frame
                }
            })
        
        # Call Claude API
        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1024,
            messages=[{"role": "user", "content": content}]
        )
        
        return jsonify({
            'answer': message.content[0].text,
            'frames_sent': min(10, len(frames))
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)