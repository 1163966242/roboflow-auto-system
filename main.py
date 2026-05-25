# --- 网络配置：为 Clash TUN 模式禁用 Python 代理 ---
# 当使用 Clash 的 TUN 模式时，所有流量都由系统级网卡接管，
# Python 脚本不应再自行设置代理，否则会造成冲突。
import os
os.environ['HTTP_PROXY'] = ''
os.environ['HTTPS_PROXY'] = ''
os.environ['http_proxy'] = ''
os.environ['https_proxy'] = ''
print("网络配置：已为 Clash TUN 模式禁用 Python 代理。")
# --- 代理配置结束 ---

# --- 从这里开始，是你的其他 import 语句 ---
import requests
import json
import time
import os
from datetime import datetime
import tempfile
from pathlib import Path
from roboflow import Roboflow

# 从 config.py 加载项目配置
from config import (
    API_KEY, WORKSPACE, PROJECT,
    TEMP_DIR, SLEEP_TIME, BATCH_SIZE
)

# --- 你的其他代码逻辑 ---

def get_images_list(page=1, per_page=100):
    """从 Roboflow API 获取图像列表"""
    try:
        # 初始化 Roboflow 对象
        rf = Roboflow(api_key=API_KEY)
        
        # 获取项目
        project = rf.workspace(WORKSPACE).project(PROJECT)
        
        # 获取最新的数据集版本
        version = project.version(1) # 假设你想获取版本 1，你可以根据需要修改
        
        # 导出数据集（这会下载一个包含图像和标注的 ZIP 文件）
        # 但我们只需要图像列表，所以我们需要遍历数据集
        dataset = version.download("coco") # 选择一个格式，如 "coco", "yolov8", "voc" 等
        
        # 从下载的数据集中获取图像列表
        images = []
        import os
        images_dir = os.path.join(dataset.location, "train", "images") # 或 "valid", "test"
        if not os.path.exists(images_dir):
            images_dir = os.path.join(dataset.location, "images") # 尝试另一个路径
        
        if os.path.exists(images_dir):
            for filename in os.listdir(images_dir):
                if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp')):
                    image_path = os.path.join(images_dir, filename)
                    # 创建一个模拟的 image_data 字典
                    image_data = {
                        'id': hash(filename), # 使用文件名的哈希作为 ID
                        'name': filename,
                        'path': image_path
                    }
                    images.append(image_data)
        
        print(f"成功从本地下载的数据集中获取了 {len(images)} 张图像信息。")
        return images[ (page-1)*per_page : page*per_page ] # 实现分页逻辑

    except Exception as e:
        print(f"使用 Roboflow SDK 获取图像列表时发生错误: {e}")
        return []

def download_image(image_data, save_path):
    """下载图像"""
    # 由于我们已经通过 SDK 下载了数据集，所以这里直接复制文件即可
    import shutil
    try:
        shutil.copy2(image_data['path'], save_path)
        return True
    except Exception as e:
        print(f"复制图像失败 {image_data['path']}: {e}")
        return False

# --- 其余代码保持不变 ---
def process_single_image(image_data):
    """处理单张图像的主逻辑"""
    # image_data 的结构取决于 API 返回的格式
    image_id = image_data.get('id', 'unknown_id')
    image_name = image_data.get('name', 'unknown.jpg')
    
    temp_image_path = os.path.join(TEMP_DIR, image_name)
    
    try:
        print(f"正在处理: {image_name} (ID: {image_id})")
        
        # 1. 下载图片 (现在是复制)
        if not download_image(image_data, temp_image_path):
            print(f"  -> 下载失败")
            return False
        
        # 2. 分析图片 (这里需要导入 analyzer.py 的逻辑)
        from analyzer import analyze_image
        tags = analyze_image(temp_image_path)
        
        # 3. 为每个标签调用写入器
        all_tags_successful = True
        for tag in tags:
            success = write_tag_to_image(image_id, tag)
            if not success:
                all_tags_successful = False
                print(f"  -> 写入标签 '{tag}' 失败")
        
        # 4. 验证标签 (这里需要导入 verifier.py 的逻辑)
        if all_tags_successful:
            from verifier import verify_tags_on_image
            expected_tags = [tag.split(':')[0] for tag in tags] # 提取标签类别名
            verification_result = verify_tags_on_image(image_id, expected_tags)
            if not verification_result:
                 print(f"  -> 验证标签失败")
                 return False
            
        print(f"  -> 处理完成")
        return True

    except Exception as e:
        print(f"处理图像 {image_name} 时发生错误: {e}")
        return False
    finally:
        # 5. 清理临时文件
        if os.path.exists(temp_image_path):
            os.remove(temp_image_path)

def write_tag_to_image(image_id, tag_string):
    """写入标签到图像 (模拟调用 tag_writer.py)"""
    # 这里需要替换为 tag_writer.py 中的实际逻辑
    # 例如，调用 make_request('POST', ...)
    # 为了演示，我们假设它成功
    print(f"    -> 写入标签: {tag_string}")
    time.sleep(SLEEP_TIME) # 避免请求过于频繁
    return True 

# --- 主流程 ---
def main():
    print("开始 Roboflow 自动标签处理流程...")
    processed_count = 0
    failed_count = 0
    page = 1

    while True:
        print(f"\n正在获取第 {page} 页图像列表...")
        images = get_images_list(page=page, per_page=BATCH_SIZE)
        
        if not images:
            print("没有更多图像，处理完成。")
            break

        for image_data in images:
            success = process_single_image(image_data)
            if success:
                processed_count += 1
            else:
                failed_count += 1

        page += 1
        time.sleep(SLEEP_TIME) # 避免请求过于频繁

    print(f"\n--- 处理完成 ---")
    print(f"成功: {processed_count}")
    print(f"失败: {failed_count}")

if __name__ == "__main__":
    # 确保临时文件夹存在
    os.makedirs(TEMP_DIR, exist_ok=True)
    
    main()