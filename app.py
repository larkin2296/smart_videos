from flask import Flask, request, jsonify, send_file
import shutil, os
from run_workflow import workflow_parse_video, workflow_split_video
from ai_split_handler import do_ai_split
from upload_file_to_oss import upload_file_to_oss, UPLOAD_PROGRESS
import uuid
from redis_helper import redis_set, redis_get
from concurrent.futures import ThreadPoolExecutor

app = Flask(__name__, static_folder='static')

app.config['MAX_CONTENT_LENGTH'] = 300 * 1024 * 1024  # 300M

executor = ThreadPoolExecutor(max_workers=2)

@app.route('/')
def index():
    # 让根目录返回 index.html
    return app.send_static_file('index.html')

# 上传接口：保存到 temp/ 并返回文件名
@app.route('/upload', methods=['POST'])
def upload():
    f = request.files['file']
    filename = f.filename
    save_path = os.path.join('temp', filename)
    os.makedirs('temp', exist_ok=True)
    f.save(save_path)
    return jsonify({'msg': '上传成功', 'filename': filename})

# 解析接口：执行提取音频、转写、分段，返回segments
@app.route('/parse_video', methods=['POST'])
def parse_video():
    data = request.get_json()
    filename = data.get('filename')
    input_video = os.path.join('temp', filename)
    wav_path = os.path.join('temp', filename.rsplit('.', 1)[0] + '.wav')
    result = workflow_parse_video(input_video, wav_path)  # 返回 {"text":..., "segments":[...]}
    # 自动存了 temp/xfyun_segments.json，无需再存一份
    return jsonify({'segments': result.get('segments', [])})

# 提交分段：用 json 切视频
@app.route('/split_video', methods=['POST'])
def split_video_api():
    segments = request.json['segments']
    input_video = request.json['filename']
    workflow_split_video(os.path.join('temp', input_video), segments)
    zip_path = 'temp/outputs.zip'
    shutil.make_archive('temp/outputs', 'zip', 'outputs')
    oss_key = f'smartvideo/outputs_{input_video}.zip'
    task_id = str(uuid.uuid4())

    executor.submit(upload_file_to_oss, zip_path, oss_key, task_id)
    return jsonify({'msg': '切分完成，正在上传OSS', 'task_id': task_id})

@app.route('/oss_upload_progress')
def oss_upload_progress():
    task_id = request.args.get('task_id')
    percent = int(redis_get(f'oss_progress:{task_id}') or 0)
    url = redis_get(f'oss_url:{task_id}')
    return jsonify({'progress': percent, 'download_url': url})

# 下载视频片段zip包（简单打包 outputs/ 下全部 mp4）
@app.route('/download_zip')
def download_zip():
    import shutil, os
    zip_path = 'temp/outputs.zip'
    shutil.make_archive('temp/outputs', 'zip', 'outputs')
    response = send_file(zip_path, as_attachment=True)
    # 文件下载响应后清理（可选，看你是否要保存zip）
    # @after_this_request 可以更优雅
    # os.remove(zip_path)
    return response

@app.route('/reset', methods=['POST'])
def reset():
    try:
        for folder in ['temp', 'outputs']:
            # 清空但保留目录
            if os.path.exists(folder):
                for filename in os.listdir(folder):
                    file_path = os.path.join(folder, filename)
                    if os.path.isfile(file_path):
                        os.remove(file_path)
                    elif os.path.isdir(file_path):
                        shutil.rmtree(file_path)
            else:
                os.makedirs(folder)
        return jsonify({'msg': '已清除缓存文件！'})
    except Exception as e:
        return jsonify({'msg': f'重置失败: {e}'}), 500
    
@app.route('/ai_split', methods=['POST'])
def ai_split():
    data = request.get_json()
    prompt = data.get("prompt", "")
    try:
        # 直接读 /temp/xfyun_segments.json
        import json
        with open("temp/xfyun_segments.json", "r", encoding="utf-8") as f:
            xf_json = json.load(f)
        segments = xf_json.get("segments", [])
        all_text = xf_json.get("text", "")   # 加上这一行！
        result_segments = do_ai_split(segments, all_text, prompt)
        return jsonify({"segments": result_segments})
    except Exception as e:
        return jsonify({"msg": f"智能分段失败: {str(e)}"}), 500

if __name__ == '__main__':
    app.run(debug=True)
