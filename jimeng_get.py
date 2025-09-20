import requests
import json
import base64
import datetime
import hashlib
import hmac
import time
from jimeng_post import post_video 

def img2base64(img_path):
    with open(img_path, "rb") as f:
        base64_data = base64.b64encode(f.read())
        return base64_data.decode()


# Properly format the Authorization header using AWS Signature V4 like in jimeng1.py
def sign(key, msg):
    return hmac.new(key, msg.encode('utf-8'), hashlib.sha256).digest()

def getSignatureKey(key, dateStamp, regionName, serviceName):
    kDate = sign(key.encode('utf-8'), dateStamp)
    kRegion = sign(kDate, regionName)
    kService = sign(kRegion, serviceName)
    kSigning = sign(kService, 'request')
    return kSigning

def create_auth_headers(access_key, secret_key, region, service, host, req_body):
    method = 'POST'
    t = datetime.datetime.utcnow()
    current_date = t.strftime('%Y%m%dT%H%M%SZ')
    datestamp = t.strftime('%Y%m%d')
    
    canonical_uri = '/'
    canonical_querystring = 'Action=CVSync2AsyncGetResult&Version=2022-08-31'
    signed_headers = 'content-type;host;x-content-sha256;x-date'
    payload_hash = hashlib.sha256(req_body.encode('utf-8')).hexdigest()
    content_type = 'application/json'
    
    canonical_headers = 'content-type:' + content_type + '\n' + 'host:' + host + \
        '\n' + 'x-content-sha256:' + payload_hash + \
        '\n' + 'x-date:' + current_date + '\n'
        
    canonical_request = method + '\n' + canonical_uri + '\n' + canonical_querystring + \
        '\n' + canonical_headers + '\n' + signed_headers + '\n' + payload_hash
        
    algorithm = 'HMAC-SHA256'
    credential_scope = datestamp + '/' + region + '/' + service + '/' + 'request'
    string_to_sign = algorithm + '\n' + current_date + '\n' + credential_scope + '\n' + hashlib.sha256(
        canonical_request.encode('utf-8')).hexdigest()
        
    signing_key = getSignatureKey(secret_key, datestamp, region, service)
    signature = hmac.new(signing_key, (string_to_sign).encode('utf-8'), hashlib.sha256).hexdigest()
    
    authorization_header = algorithm + ' ' + 'Credential=' + access_key + '/' + \
        credential_scope + ', ' + 'SignedHeaders=' + \
        signed_headers + ', ' + 'Signature=' + signature
        
    return {
        'X-Date': current_date,
        'Authorization': authorization_header,
        'X-Content-Sha256': payload_hash,
        'Content-Type': content_type
    }
def recieve_result(task_id):
    url="https://visual.volcengineapi.com?Action=CVSync2AsyncGetResult&Version=2022-08-31"

    body={
    "req_key": "jimeng_t2v_v30",
    "task_id": task_id}

    # 请求凭证
    access_key = 'AKLTZDYzYmE1MTg0ZTg4NDU2ODlmZmFkYzZiNWZjYTY3MWY'
    secret_key = 'WlROaU5UZGlPRFE1TURBNE5HRTROams1TldWbU1XVTRORGt4WTJReVl6Zw=='

    # 创建正确的headers
    headers = create_auth_headers(
        access_key, 
        secret_key, 
        'cn-north-1', 
        'cv', 
        'visual.volcengineapi.com',
        json.dumps(body)
    )
    video_url=""
    while len(video_url)<5:
        time.sleep(1)  # 等待10秒以确保视频生成完成
        response=requests.post(url, json=body, headers=headers)  
        video_url=response.json()["data"]["video_url"]
    print(video_url)
    # 下载视频
    video_response = requests.get(video_url)
    #时间戳
    timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
    video_path=f"{timestamp}.mp4"
    with open(video_path, "wb") as f:
        f.write(video_response.content)
        print("视频下载完成")
    return video_path
if __name__ == "__main__":
    img_path=r"C:\Users\wangxingfeng\Pictures\dog2.png"
    access_key=""
    secret_key=""

    prompt="狗狗在候车厅里拖地,动作酷炫，结果拖把洒出好多五颜六色的粉末，接着把粉末洒向镜头前，镜头随之穿过粉末"
    task_id=post_video(img_path=img_path,access_key=access_key,secret_key=secret_key,prompt=prompt,aspect_ratio="16:9")
    video_path=recieve_result(task_id=task_id)
    print(video_path)