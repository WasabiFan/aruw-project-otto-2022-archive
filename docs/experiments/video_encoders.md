# Video Encoders

## Experiment

This experiment tested various video encoders using the Moviepy and OpenCV VideoWriter libraries.
Code for the experiment can be found in the the vision-experiments repo on the video-experiments branch.

### Data:
- Spread sheet: https://docs.google.com/spreadsheets/d/1VDUBLQ3dgVHlgitdROp62NUrISgW_Y5S0yFzk2ldR9k/edit?usp=sharing

## Results
OpenCV VideoWriter with XVID codec was determined to be the most suitable.

MoviePy as a library lacked documentation, such as not have documentation on the bitrate parameter
when writing videos. Moviepy also ran slower on the Jetson for the MP4 codec compared to VideoWriter.
The peak signal noise ratio was also lower on Moviepy, as output videos are a little pixelated.
This is because the bitrate parameter couldn't be adjusted.

YV12 and rawvideo codecs used too much disk space, so they aren't viable.