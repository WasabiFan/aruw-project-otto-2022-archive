#!/usr/bin/env python3

"""
Standalone Python utility script to manage the Otto service on a Jetson.
Intended to be run directly, outside of Poetry.
"""

import os
import shutil
import subprocess
import sys

SERVICE_NAME = "project_otto.service"
SERVICE_FOLDER = "/etc/systemd/system/"
SERVICE_ABS_PATH = os.path.join(SERVICE_FOLDER, SERVICE_NAME)

SERVICE_FILE_LOCAL_PATH = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "assets", SERVICE_NAME)
)


def exec(command: str):
    try:
        _ = subprocess.run(command, check=True, shell=True)
    except subprocess.CalledProcessError as e:
        print(e)
        sys.exit(1)


def stop_service():
    if os.path.exists(SERVICE_ABS_PATH):
        exec(f"sudo systemctl stop {SERVICE_NAME}")


def start_service():
    exec(f"sudo systemctl start {SERVICE_NAME}")


def disable_service():
    if os.path.exists(SERVICE_ABS_PATH):
        exec(f"sudo systemctl disable {SERVICE_NAME}")
        print("Service successfully disabled")
    else:
        print("Service file not found on system, disable is unnecessary")


def enable_service():
    _ = shutil.copyfile(SERVICE_FILE_LOCAL_PATH, SERVICE_ABS_PATH)

    exec(f"sudo systemctl enable {SERVICE_NAME}")
    print("Service successfully enabled")


def status_service():
    # TODO: no output?
    exec(f"sudo systemctl status {SERVICE_NAME}")


def print_usage():
    print(f"Usage: {sys.argv[0]} [enable|disable|start|stop|status]")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print_usage()
        sys.exit(1)

    _, action = sys.argv

    if action == "enable":
        stop_service()
        enable_service()
    elif action == "disable":
        stop_service()
        disable_service()
    elif action == "start":
        start_service()
    elif action == "stop":
        stop_service()
    elif action == "status":
        status_service()
    else:
        print_usage()
        sys.exit(1)
