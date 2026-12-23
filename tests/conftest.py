import os
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
# Tests never call the AI or GitHub with real keys.
os.environ["ADAPTION_API_KEY"] = ""
os.environ["GITHUB_TOKEN"] = ""
