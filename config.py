import os
from dotenv import load_dotenv

load_dotenv()

PEXELS_API_KEY = os.getenv("PEXELS_API_KEY", "")

# Video settings
TARGET_WIDTH = 1280
TARGET_HEIGHT = 720
TARGET_FPS = 30
TARGET_DURATION = 15 * 60  # 15 minutes in seconds
MAX_SEGMENT_DURATION = 25  # max seconds per clip segment before switching

# Directories
CLIPS_DIR = "clips"
OUTPUT_DIR = "output"
MUSIC_PATH = "music/background.mp3"

# Pexels search queries for toy cars on sand
SEARCH_QUERIES = [
    "toy cars sand",
    "toy trucks sandbox children",
    "toy excavator sand",
    "construction toy trucks",
    "children playing toy vehicles outdoor",
    "toy dump truck sand play",
    "kids toy cars beach",
]

# Vehicle labels shown in video (Latin so fonts render correctly)
VEHICLE_LABELS = [
    ("XE TAI", (255, 220, 0)),       # Yellow  - Truck
    ("MAY XUC", (255, 80, 0)),       # Orange  - Excavator
    ("XE UI DAT", (220, 50, 50)),    # Red     - Bulldozer
    ("XE BEN", (0, 160, 240)),       # Blue    - Dump truck
    ("XE CAU", (0, 200, 80)),        # Green   - Crane
    ("XE CUU HOA", (255, 30, 30)),   # Red     - Fire truck
    ("XE JEEP", (80, 200, 80)),      # Green   - Jeep
    ("XE CANH SAT", (50, 50, 220)),  # Blue    - Police car
]
