import os

from app.core.config import get_settings

os.environ["ENABLE_AI_EXPLANATIONS"] = "false"
os.environ["NVIDIA_API_KEY"] = ""
get_settings.cache_clear()
