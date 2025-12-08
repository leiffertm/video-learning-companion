from flask import Flask, request, jsonify
from video_processor import VideoProcessor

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
        
        # Extract frames (every 10 seconds for now)
        frames = processor.extract_frames(video_path, interval_seconds=10)
        
        # Get transcript
        transcript = processor.get_transcript(url)
        
        return jsonify({
            'video_id': info['id'],
            'title': info['title'],
            'frame_count': len(frames),
            'transcript_segments': len(transcript) if transcript else 0,
            'transcript': transcript
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)