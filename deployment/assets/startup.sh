#!/bin/bash

set -e

echo
echo
echo "PROJECT OTTO ROOT STARTUP SCRIPT BEGINNING =========="

# kill the children if our service is stopped
# https://stackoverflow.com/questions/33325301/killing-a-bash-script-does-not-kill-child-processes
trap 'kill $(jobs -p)' EXIT

set_max_perf() {
    # Small sleep to ensure that setting power modes takes effect. Doing so immediately on boot sometimes doesn't "stick".
    sleep 5

    nvpmodel -m 0
    jetson_clocks --fan

    echo "nvpmodel and jetson_clocks complete"
}

set_max_perf &

runuser -l aruw -c '
    set -e
    echo "Startup script running as ARUW user"

    source /home/aruw/cockpit/bin/activate
    cd /home/aruw/project-otto/
    while [ 1 ]; do
        # TODO: use a config file outside of source control
        poetry run main example_config.yaml || true
        echo "Vision process exited; restarting..."
    done
    '
