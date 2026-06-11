import sys, os
_project_root = os.path.dirname(os.path.abspath(__file__))
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)
from weather_ui import run

if __name__ == "__main__":
    run()
