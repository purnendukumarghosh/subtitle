import whisper
import os
import datetime

def format_timestamp(seconds: float) -> str:
    """Converts seconds to SRT timestamp format (HH:MM:SS,mmm)."""
    td = datetime.timedelta(seconds=seconds)
    total_seconds = int(td.total_seconds())
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    seconds_int = total_seconds % 60
    milliseconds = int(td.microseconds / 1000)
    
    return f"{hours:02}:{minutes:02}:{seconds_int:02},{milliseconds:03}"

def generate_srt_content(transcription_result) -> str:
    """Formats whisper transcription result into SRT format."""
    segments = transcription_result['segments']
    srt_output = ""
    
    for i, segment in enumerate(segments, start=1):
        start_time = format_timestamp(segment['start'])
        end_time = format_timestamp(segment['end'])
        text = segment['text'].strip()
        
        srt_output += f"{i}\n"
        srt_output += f"{start_time} --> {end_time}\n"
        srt_output += f"{text}\n\n"
        
    return srt_output

def generate_subtitles(video_path: str, model_size: str = "base") -> str:
    """
    Generates subtitles for the given video file.
    Returns the path to the generated SRT file.
    """
    print(f"Loading Whisper model ('{model_size}')...")
    model = whisper.load_model(model_size)
    
    print(f"Transcribing '{video_path}'... This may take a while.")
    # Whisper handles audio extraction internally using ffmpeg
    result = model.transcribe(video_path)
    
    srt_content = generate_srt_content(result)
    
    base_name = os.path.splitext(video_path)[0]
    srt_path = f"{base_name}.srt"
    
    with open(srt_path, "w", encoding="utf-8") as f:
        f.write(srt_content)
        
    print(f"Subtitles saved to: {srt_path}")
    return srt_path
