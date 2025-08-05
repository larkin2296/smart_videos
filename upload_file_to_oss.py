import oss2
import os
from redis_helper import redis_set, redis_get

# 用于保存每个任务的进度百分比
UPLOAD_PROGRESS = {}

class ProgressPercentage(object):
    def __init__(self, filename, task_id=None, callback=None):
        self._filename = filename
        self._size = float(os.path.getsize(filename))
        self._callback = callback
        self._task_id = task_id

    def __call__(self, consumed_bytes, total_bytes):
        percentage = int(consumed_bytes / total_bytes * 100)
        if percentage > 100:
            percentage = 100
        # 关键：**每次都实时写 redis**
        if self._task_id:
            redis_set(f'oss_progress:{self._task_id}', percentage, expire=7200)
        if self._callback:
            self._callback(percentage)

def upload_file_to_oss(local_file, oss_key, task_id=None, progress_callback=None, expire_seconds=3600):
    """
    上传本地大文件到阿里云 OSS，支持分片上传和进度回调，并生成临时签名URL
    :param local_file: 本地文件路径
    :param oss_key: OSS上的对象名
    :param task_id: 当前上传任务id，便于进度查询
    :param progress_callback: 额外的进度回调
    :param expire_seconds: 签名URL有效期（秒），默认1小时
    :return: 文件临时下载链接
    """
    auth = oss2.Auth(os.environ.get('OSS_ACCESS_KEY_ID'), os.environ.get('OSS_ACCESS_KEY_SECRET'))
    bucket = oss2.Bucket(auth, os.environ.get('OSS_ENDPOINT'), os.environ.get('OSS_BUCKET_NAME'))
    part_size = 10 * 1024 * 1024

    progress = ProgressPercentage(local_file, task_id=task_id, callback=progress_callback)
    oss2.resumable_upload(
        bucket, oss_key, local_file,
        multipart_threshold=part_size,
        part_size=part_size,
        progress_callback=progress
    )
    if task_id:
        # 上传完成，100%和下载地址都写入 redis
        redis_set(f'oss_progress:{task_id}', 100, expire=7200)
        signed_url = bucket.sign_url('GET', oss_key, expire_seconds)
        redis_set(f'oss_url:{task_id}', signed_url, expire=expire_seconds)

# 示例用法
if __name__ == '__main__':
    def print_progress(percent):
        print(f"上传进度: {percent}%")

    url = upload_file_to_oss("temp/outputs.zip", "test/outputs.zip", print_progress)
    print("下载地址：", url)
