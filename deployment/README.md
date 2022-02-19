# Utilities and configuration files for deploying Project Otto

This directory provides the necessary configuration for using this codebase on-robot. It is specific
to our Jetson environment and is not indented to be used on other hardware. 

## ottoctl

ottoctl is a utility script to be run by hand. It can be used to enable/disable the auto-start
service, start/stop the service manually, and check its status. It is mostly just a wrapper around
`systemctl`.

The "ctl" stands for "control", mimicking `systemctl`.

## project_otto.service

A systemd unit configuration file (background service definition) for our system. It just asks
systemd to run `startup.sh` on boot.

## `startup.sh`

A Bash script launched by the systemd service to run and oversee the Project Otto execution. This
script is run as root. It hotwires the power profile of the Jetson to be as performant as possible
and then drops to the normal user privilege level to run Project Otto. It invokes it via Poetry as
normal, within our "cockpit" virtualenv. If the system exits for any reason, it automatically
restarts it.
