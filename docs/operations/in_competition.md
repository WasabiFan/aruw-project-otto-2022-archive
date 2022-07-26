# Operations overview: at the competition

Ensure you have reviewed the other sections in [](/operations) before continuing.

When at the competition, a few things change relative to the typical development cycle. This page
outlines those changes and how they should be handled.

## Jetsons have no Internet access

At the venue, it is generally disallowed to start your own Wi-Fi networks. This means our Jetsons
don't have internet access in the pits (and certainly, not on the field).

To deploy code, we must use git on a host laptop to stand in for pulling from GitLab. See
[here](file_transfer.md#with-git-for-source-code) for instructions in doing this.

To deploy new model weights or retrieve logs/videos, we use one of the rsync or scp options from
[this page](/operations/file_transfer).

## Jetsons require disk space to store videos

We store match recordings and logs on an external NVMe SSD drive mounted on each Jetson. Files must
be periodically pulled and deleted from this drive, being extremely careful to ensure we don't lose
data. Make sure that you check around once a day, and once immediately before a competition, on
every robot to ensure that they have plenty of free disk space.

One easy way to check for free disk space is `df -h /media/aruw/Data`.

See [](file_transfer.md#with-pre-built-data-scripts) for more information on easy ways to
pull files.

## Every failure must be investigated

Check with the pilots after each match, and do periodic reliability testing. If the vision system
ever stops working or fails to boot, it must be investigated.

Checking the logs is a good first step. You can inspect the accompanying videos to narrow down
possible causes. Once you have candidates, attempt to rule them out as best you can, either by
fixing software errors or investigating hardware reliability.

Remember: a system that fails one in ten times on a single robot fails every match in an RMUC squad
of many robots.

## Changes should be minimized

We don't want to change things unless absolutely necessary; every change could have unforeseen
side-effects. It is up to the team to decide what is sufficiently important to be changed; however,
ensure you never make a change not already agreed to on a robot, and that any changes made
temporarily are reverted as soon as possible.
