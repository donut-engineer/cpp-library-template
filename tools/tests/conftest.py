import sys
from pathlib import Path

# Make `import add_library` work without packaging the tool.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
