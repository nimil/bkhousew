"""
存储路径工具
"""
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


def get_data_dir() -> str:
    path = os.path.join(BASE_DIR, "data")
    os.makedirs(path, exist_ok=True)
    return path


def get_logs_dir() -> str:
    path = os.path.join(BASE_DIR, "logs")
    os.makedirs(path, exist_ok=True)
    return path


def get_prompts_dir() -> str:
    path = os.path.join(BASE_DIR, "prompts")
    os.makedirs(path, exist_ok=True)
    return path
