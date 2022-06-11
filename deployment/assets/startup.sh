#!/bin/bash

set -e

echo
echo
echo "PROJECT OTTO ROOT STARTUP SCRIPT BEGINNING =========="

# kill the children if our service is stopped
# https://stackoverflow.com/questions/33325301/killing-a-bash-script-does-not-kill-child-processes
trap 'kill $(jobs -p)' EXIT

set_max_perf() {
    sleep 1
    nvpmodel -m 0
    sleep 1
    jetson_clocks --fan

    echo "nvpmodel and jetson_clocks complete"
}

set_max_perf
sleep 1

runuser -l aruw -c '
    set -e
    echo "Startup script running as ARUW user"

    source /home/aruw/cockpit/bin/activate
    cd /home/aruw/project-otto/
    while [ 1 ]; do
        # Silent mode, log errors only
        poetry run main /home/aruw/local_config.yaml base_config.yaml --silent || true
        echo "Vision process exited; restarting..."
    done
    '
