from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from traffic_violation.demo import create_demo

if __name__=='__main__':
    video,replay=create_demo(Path(__file__).resolve().parent.parent/'data'/'demo')
    print(f'Synthetic fixture (NOT model output): {video}\nReplay: {replay}')
