from pathlib import Path
import sys
# In this workspace test-only packages are installed into a local directory.
if Path(".testdeps").is_dir():
    sys.path.append(str(Path(".testdeps").resolve()))
