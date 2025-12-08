from flask import Flask, request, jsonify
from video_processor import VideoProcessor
import cv2
import base64
import os
from anthropic import Anthropic
from flask_cors import CORS
from dotenv import load_dotenv
load_dotenv()

# Load API key
api_key = os.getenv('ANTHROPIC_API_KEY')
if not api_key:
    raise ValueError("ANTHROPIC_API_KEY not set")

client = Anthropic(api_key=api_key)

app = Flask(__name__)
CORS(app)
processor = VideoProcessor()

@app.route('/process-video', methods=['POST'])
def process_video():
    data = request.get_json()
    url = data.get('url')
    interval_seconds = data.get('interval_seconds', 30)
    
    if not url:
        return jsonify({'error': 'No URL provided'}), 400
    
    try:
        # Download video
        video_path, info = processor.download_video(url)
        
        # Calculate smart interval based on video duration
        cap = cv2.VideoCapture(str(video_path))
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration_seconds = total_frames / fps if fps > 0 else 0
        cap.release()
        
        # Target max 20 frames
        target_max_frames = 20
        estimated_frames = duration_seconds / interval_seconds
        
        # If we'd get too many frames, increase interval
        if estimated_frames > target_max_frames:
            adjusted_interval = duration_seconds / target_max_frames
        else:
            adjusted_interval = interval_seconds
        
        # Extract frames with adjusted interval
        frames = processor.extract_frames(str(video_path), interval_seconds=adjusted_interval)
        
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
    interval_seconds = data.get('interval_seconds', 10) 
    
    if not video_id or not question:
        return jsonify({'error': 'video_id and question required'}), 400
    
    try:
        # Load video and extract data
        video_path = processor.output_dir / f"{video_id}.mp4"
        if not video_path.exists():
            return jsonify({'error': 'Video not found. Process it first with /process-video'}), 404
        
        # Extract frames and transcript
        frames = processor.extract_frames(str(video_path), interval_seconds=interval_seconds)
        transcript_data = processor.get_transcript(f"https://www.youtube.com/watch?v={video_id}")
        
        # Build message content for Claude
        content = [{"type": "text", "text": f"Question about this video: {question}\n\nTranscript:\n"}]
        
        # Add transcript - use dot notation for objects
        if transcript_data:
            for segment in transcript_data:
                content[0]["text"] += f"[{segment.start:.1f}s] {segment.text}\n"
        
        # Add frames as images
        max_frames = min(len(frames), 20)
        for frame_data in frames[:max_frames]:  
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
            'frames_sent': max_frames
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)