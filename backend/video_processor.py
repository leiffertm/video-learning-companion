import yt_dlp
import cv2
from pathlib import Path
from youtube_transcript_api import YouTubeTranscriptApi
import re
class VideoProcessor:
    def __init__(self, output_dir="downloads"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
    
    def download_video(self, youtube_url):
        ydl_opts = {
            'format': 'best[ext=mp4]/best',
            'outtmpl': str(self.output_dir / '%(id)s.%(ext)s'),
            'extractor_args': {'youtube': {'player_client': ['android', 'web']}},
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(youtube_url, download=True)
            video_path = self.output_dir / f"{info['id']}.mp4"
            return str(video_path), info
    
    def extract_frames(self, video_path, interval_seconds=5):
        """Extract frames at regular intervals"""
        cap = cv2.VideoCapture(video_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_interval = int(fps * interval_seconds)
        
        frames = []
        frame_count = 0
        
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            
            if frame_count % frame_interval == 0:
                timestamp = frame_count / fps
                frames.append({
                    'timestamp': timestamp,
                    'frame': frame
                })
            
            frame_count += 1
        
        cap.release()
        return frames

    def get_transcript(self, youtube_url):
        """Get transcript with timestamps"""
        video_id = self._extract_video_id(youtube_url)
        
        try:
            api = YouTubeTranscriptApi()
            transcript = api.fetch(video_id)
            return transcript
        except Exception as e:
            print(f"Could not fetch transcript: {e}")
            return None
    
    def _extract_video_id(self, url):
        """Extract video ID from various YouTube URL formats"""
        patterns = [
            r'(?:v=|\/)([0-9A-Za-z_-]{11}).*',
            r'(?:embed\/)([0-9A-Za-z_-]{11})',
            r'^([0-9A-Za-z_-]{11})$'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        
        raise ValueError(f"Could not extract video ID from URL: {url}")

if __name__ == "__main__":
    processor = VideoProcessor()
    
    url = "https://www.youtube.com/watch?v=jLOuMXnM5wk"
    
    # Download and extract frames
    video_path, info = processor.download_video(url)
    print(f"Downloaded: {info['title']}")
    
    frames = processor.extract_frames(video_path, interval_seconds=10)
    print(f"Extracted {len(frames)} frames")
    
    # Get transcript
    transcript = processor.get_transcript(url)
    if transcript:
        print(f"Got transcript with {len(transcript)} segments")
        print(f"First segment: {transcript[0]}")
