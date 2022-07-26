# Running Project Otto

## Launching the Project Otto app

Note: this only applies to running on a Jetson. We do not currently support the end-to-end loop on host PCs.

### One-time launch (for development)

1. [Connect to the Jetson in question.](connectivity) vscode's "Remote - SSH" feature makes this convenient.
1. Make sure that the service isn't already running in the background. You can `disable` and `stop`
   it as shown in the section below.
1. Run `sudo nvpmodel -m 0 && sudo jetson_clocks --fan`. You need to do this
   **every time you reboot**.
1. Activate the virtualenv. Run `source ~/cockpit/bin/activate`. You need to do this for
   **every new terminal** you wish to run poetry commands in.
1. (Alternatively, run `source ~/dev_startup.sh` to combine the above two steps)
1. `cd ~/project-otto`
1. `poetry run main ~/local_config.yaml example_config.yaml`

It will run until killed with <kbd>Ctrl</kbd>+<kbd>C</kbd>.

### Automatic on boot (for competition, testing)

`ottoctl COMMAND`, where `COMMAND` is one of:
  - `enable`: Configure the service to run automatically on boot
  - `disable`: Inverse of the above
  - `start`: Launch the service in the background
  - `stop`: Stop the service. Only applies if Project Otto was run by the service; if you ran
     `poetry` manually, this does not work.
  - `status`: Check the status of the service and the most recent log output.

To prepare for competition, use `ottoctl enable` to configure the service to start on boot.
Remember that when you connect to a Jetson and the service is already running in the background, you
cannot start a new instance manually: it will conflict with the existing instance. `stop` the
service before continuing.

_Note:_ `ottoctl` is an alias for `~/project-otto/deployment/ottoctl.py`. Invoking the Python script
manually will have the same effect. This alias is configured by [jetson-setup](https://gitlab.com/aruw/vision/jetson-setup).

## Debugging and monitoring

### Connecting to the visual debug stream

The debug stream is crucial for inspecting the behavior of Project Otto. Note that when it's open
the application will run a bit slower than normal.

In a browser, open `http://HOSTNAME:8000/`, replacing `HOSTNAME` with either the IP address or
hostname of the Jetson.

### Inspecting logs and output

#### Location

When running via the service, logs will be output to a file called `log.txt` in the appropriate log
session directory. These typically live in `/media/aruw/Data/project_otto_match_data/`. The highest
number is the most recent one.

There is a symbolic link (alias) to this directory in the home directory, accessed as
`~/match_data/`. Further, the data directory contains a symbolic link to the most recent session.

In other words, the following links exist:
- `~/match_data` -> `/media/aruw/Data/project_otto_match_data/`
-  `/media/aruw/Data/project_otto_match_data/latest` -> `/media/aruw/Data/project_otto_match_data/session_NNNN`

To access the most recent log file, combine them together: `~/match_data/latest/log.txt`.

#### Commands

**Logs:**

- **Print the full log history (might be long):** `cat ~/match_data/latest/log.txt`
- **Print just the most recent lines:** `tail ~/match_data/latest/log.txt`
- **Print the logging output live as it is printed:** `tail -f ~/match_data/latest/log.txt`

**stdout of the service (only contains fatal errors and prints):**
- **Open a `less` instance with all the recent logged output:**  `sudo journalctl -u project_otto.service`
- **Same as above, but print output live:** `sudo journalctl -u project_otto.service --follow`
