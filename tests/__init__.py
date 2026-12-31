import os
import sys
from pathlib import Path


# Same import root as main.py: the project folder.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# The tests open no window and play no sound.
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
