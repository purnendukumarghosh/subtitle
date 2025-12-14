import argparse
import os
import subprocess
import sys
from subtitle_generator import generate_subtitles

def get_vlc_path():
    """Returns the path to VLC executable on macOS."""
    # Standard path on macOS
    path = "/Applications/VLC.app/Contents/MacOS/VLC"
    if os.path.exists(path):
        return path
    
    # Fallback to checking PATH (e.g. if installed via brew)
    try:
        subprocess.run(["vlc", "--version"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return "vlc"
    except FileNotFoundError:
        return None

def main():
    parser = argparse.ArgumentParser(description="Auto generate subtitles and play in VLC.")
    parser.add_argument("video_path", help="Path to the video file.")
    parser.add_argument("--model", default="base", help="Whisper model size (tiny, base, small, medium, large). Default: base")
    parser.add_argument("--force", action="store_true", help="Force regenerate subtitles even if SRT exists.")
    
    args = parser.parse_args()
    
    video_path = os.path.abspath(args.video_path)
    if not os.path.exists(video_path):
        print(f"Error: Video file not found: {video_path}")
        sys.exit(1)
        
    srt_path = os.path.splitext(video_path)[0] + ".srt"
    
    if os.path.exists(srt_path) and not args.force:
        print(f"Found existing subtitle file: {srt_path}")
        print("Using existing subtitles. Use --force to regenerate.")
    else:
        try:
            srt_path = generate_subtitles(video_path, model_size=args.model)
        except Exception as e:
            print(f"Error generating subtitles: {e}")
            sys.exit(1)
            
    vlc_exec = get_vlc_path()
    if not vlc_exec:
        print("Error: VLC Media Player not found. Please install VLC.")
        sys.exit(1)
        
    print(f"Launching VLC with video: {video_path}")
    print(f"Loading subtitles: {srt_path}")
    
    # Launch VLC
    # --subtitle-file seems to be deprecated or inconsistent? usually just passing the file works if same name
    # But we can force it just in case.
    # On macOS CLI, typical usage: /path/to/vlc video.mp4 --sub-file=subs.srt
    
    cmd = [vlc_exec, video_path, f"--sub-file={srt_path}"]
    
    # VLC on Mac usually forks and returns immediately if we don't block. 
    # But usually we just want to launch it.
    subprocess.Popen(cmd)

if __name__ == "__main__":
    main()
