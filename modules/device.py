import shutil
import subprocess

def run_readonly(args):
    if not shutil.which(args[0]):
        return ""
    try:
        p = subprocess.run(
            args, capture_output=True,
            text=True, timeout=8
        )
        return p.stdout.strip() if p.returncode == 0 else ""
    except (OSError, subprocess.TimeoutExpired):
        return ""

def get_adb_devices():
    output = run_readonly(["adb", "devices"])
    result = []
    for line in output.splitlines()[1:]:
        parts = line.split()
        if len(parts) >= 2 and not parts[0].startswith("*"):
            result.append((parts[0], parts[1]))
    return result

def get_fastboot_devices():
    output = run_readonly(["fastboot", "devices"])
    result = []
    for line in output.splitlines():
        parts = line.split()
        if len(parts) >= 2:
            result.append((parts[0], parts[1]))
    return result

def get_property(name):
    return run_readonly(["adb", "shell", "getprop", name])
