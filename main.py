"""
DevToolbox - Main entry point
"""
import sys
import os

# Ensure the project root is on the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import DevToolboxApp

if __name__ == "__main__":
    app = DevToolboxApp()
    app.mainloop()
