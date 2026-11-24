"""Generate Midnight Glass opacity for the current operating system."""
import sys

print(f"background_opacity {0.25 if sys.platform.startswith('linux') else 0.75}")
