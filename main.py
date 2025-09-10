#!/usr/bin/python3
import json
import os
import subprocess

configs = [
    {
        "monitors_connected": ["eDP-1", "serial1", "serial2"],
        "serial1": "preffered,1920x-1080,1",
        "serial2": "preffered,0x-1080,1",
        "eDP-1": "preffered,0x0,1",
        "lid-open": True
    }
]

def get_monitors():
    result = subprocess.run(['hyprctl', 'monitors', '-j'], stdout=subprocess.PIPE, env=os.environ)
    return json.loads(result.stdout)

# Find monitor port by serial number or name
def find_monitor_by_serial_or_name(monitors, identifier):
    for monitor in monitors:
        if monitor['serial'] == identifier or monitor['name'] == identifier:
            return monitor
    return None

def is_lid_open():
    path = '/proc/acpi/button/lid/LID/state'
    try:
        with open(path) as f:
            return f.read().split(':')[1].strip() == "open"
    except FileNotFoundError:
        return 'unknown'

def execute_monitor_command(cmd):
    print("Executing:", cmd)
    subprocess.run(['hyprctl', 'keyword', 'monitor', cmd])

monitors = get_monitors()

for config in configs:
    # Check lid state
    if config.get('lid-open') is not None:
        if config['lid-open'] != is_lid_open():
            continue

    # Check if all required monitors are connected
    if all(find_monitor_by_serial_or_name(monitors, m) for m in config['monitors_connected']):
        for monitor in config['monitors_connected']:
            monitor_cfg = config.get(monitor)
            if not monitor_cfg:
                continue
            mon_name = find_monitor_by_serial_or_name(monitors, monitor)['name']
            execute_monitor_command(f"{mon_name},{monitor_cfg}")
