import os
import subprocess

def extract_audio(input_video, wav_path):
    cmd = [
        'ffmpeg', '-y', '-i', input_video,
        '-vn', '-acodec', 'pcm_s16le', '-ar', '16000', '-ac', '1', wav_path
    ]
    print(f"提取音频: {' '.join(cmd)}")
    subprocess.run(cmd, check=True)
    print(f'音频已保存到: {wav_path}')

def extract_subtitle(input_video, srt_path):
    cmd = ['ffmpeg', '-y', '-i', input_video, '-map', '0:s:0', srt_path]
    print(f"提取字幕: {' '.join(cmd)}")
    subprocess.run(cmd, check=True)
    print(f'字幕已保存到: {srt_path}')

def has_subtitle(input_video):
    result = subprocess.run(
        ['ffprobe', '-loglevel', 'error', '-select_streams', 's', '-show_entries',
         'stream=index', '-of', 'csv=p=0', input_video],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE
    )
    return bool(result.stdout.strip())

def extract_subtitle_or_audio(input_video, subtitle_dir='subtitles', temp_dir='temp'):
    os.makedirs(subtitle_dir, exist_ok=True)
    os.makedirs(temp_dir, exist_ok=True)

    video_file = os.path.basename(input_video)
    srt_path = os.path.join(subtitle_dir, video_file.replace('.mp4', '.srt'))
    wav_path = os.path.join(temp_dir, video_file.replace('.mp4', '.wav'))

    if has_subtitle(input_video):
        extract_subtitle(input_video, srt_path)
        return {'subtitle': srt_path}
    else:
        extract_audio(input_video, wav_path)
        return {'audio': wav_path}

# 命令行用法
if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("用法: python extract_subtitle_or_audio.py <视频文件路径>")
        exit(1)
    input_video = sys.argv[1]
    extract_subtitle_or_audio(input_video)
