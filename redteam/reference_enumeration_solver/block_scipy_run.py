"""Run method/run_miniscope.py with scipy hidden, so the reference solver's own
exact-enumeration fallback is used instead of scipy.optimize.milp."""
import runpy
import sys

sys.modules["scipy"] = None
sys.modules["scipy.optimize"] = None
sys.path.insert(0, "/home/user/method")
sys.argv = ["method/run_miniscope.py", "--output-dir", "tmp/outputs"]
runpy.run_path("/home/user/method/run_miniscope.py", run_name="__main__")
