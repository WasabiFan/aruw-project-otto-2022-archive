# Transferring files to/from a host PC

This section outlines the options available for moving files and code between a PC and a Jetson.
These are especially important in competition when you do not have Internet access; they work when
completely offline.

**Run all commands in this section on a host PC, _not_ on the Jetson, unless otherwise noted!**

## With Visual Studio Code Remote: SSH

This is the recommended way of developing code on-robot. Identify the IP address or hostname of the
target Jetson and connect using the [VSCode Remote: SSH extension](https://code.visualstudio.com/docs/remote/ssh).

## With `rsync` (recommended on Linux)

To send files to the device:

```
rsync -ar --progress ./local/path/to/files aruw@JETSON_HOSTNAME:/remote/path/to/files
```

To pull files from the device:

```
rsync -ar --progress aruw@JETSON_HOSTNAME:/remote/path/to/files ./local/path/to/files
```

## With `scp` (all platforms)

To send files to the device:

```
scp ./local/path/to/files aruw@JETSON_HOSTNAME:/remote/path/to/files
```

To pull files from the device:

```
scp aruw@JETSON_HOSTNAME:/remote/path/to/files ./local/path/to/files
```

## With pre-built data scripts

Work-in-progress (TODO). See: https://gitlab.com/aruw/vision/project-otto-scripts

## With `git`, for source code

This is the preferred option for deploying new code onto a Jetson when in competition.

**Overview:**

With this technique, your host PC (laptop) will be acting in place of a typical git remote (like
GitLab). You will be updaing the Jetson's view of GitLab as if it had just fetched the new changes,
and then fast-forward merge those changes into the local copy.

**Steps:**

Before beginning, choose the branch you'd like to update on the Jetson. **All changes you want to
deploy must be committed.** If on `main`, ensure it's "stock" main, not something custom.

1. **Host PC:** `cd` into your local clone of `project_otto`
1. **Host PC:** Check out the branch and version you would like to deploy.
1. **Host PC:** `git remote add local-jetson aruw@192.168.55.1:/home/aruw/project-otto/.git`
1. **Host PC:** `git push local-jetson origin/BRANCHNAME`
1. **Jetson:** `git merge origin/BRANCHNAME`

## With the file share, browsing for logs and videos

Our Jetsons are configured to host a network file share using the SMB protocol. You can explore the
NVMe storage drive, including log files and saved video, using a normal file browser.

**On Windows:** In File Explorer, type `\\192.168.55.1\` into the path bar, and hit <kbd>Enter</kbd>

**On Linux/macOS:** Find the "add network location" dialog box, and enter `smb://192.168.55.1/`

There is no username or password required; guest access should work.

You can replace `192.168.55.1` with a hostname or other IP address as desired.
