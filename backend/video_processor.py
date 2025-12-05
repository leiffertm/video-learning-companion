import yt_dlp
import cv2
from pathlib import Path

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

if __name__ == "__main__":
    # Test with a short video
    processor = VideoProcessor()
    video_path, info = processor.download_video("https://www.youtube.com/watch?v=jLOuMXnM5wk")
    print(f"Downloaded: {info['title']}")
    frames = processor.extract_frames(video_path, interval_seconds=10)
    print(f"Extracted {len(frames)} frames")
