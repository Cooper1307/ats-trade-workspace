import subprocess
import os

try:
    cmd = 'wmic process where "name=\'msedge.exe\'" get ProcessId,CommandLine'
    output = subprocess.check_output(cmd, shell=True, text=True, errors='ignore')
    for line in output.splitlines():
        if 'ATS_Elevator_Catalog_2026_EN.pdf' in line:
            print("Found PDF in Edge line:", line)
        elif '--headless' in line:
            print("Found headless Edge line:", line)
except Exception as e:
    print("Error:", e)
