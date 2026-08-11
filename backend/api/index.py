import os
import sys

# Ensure the root directory of the backend is in Python's search path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.main import app
