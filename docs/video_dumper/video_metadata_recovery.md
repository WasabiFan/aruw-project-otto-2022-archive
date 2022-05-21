# Recovering video metadata

Videos output by gstreamer video dumper have corrupted metadata in the case
of a crash or the user spamming `Ctrl-C`. The metadata can be recovered
using ffmpeg:

`ffmpeg -i <input>.mkv -c:v copy -c:a copy <output>.mkv`