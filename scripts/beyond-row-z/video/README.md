The full Chelsea video (10:07) is saved here in two parts because GitHub refuses files over 100 MB.
Join them without losing quality:

    printf "file 'chelsea-full-video-part0.mp4'\nfile 'chelsea-full-video-part1.mp4'\n" > parts.txt
    ffmpeg -f concat -safe 0 -i parts.txt -c copy chelsea-full-video.mp4

To build it again: prepare.sh, render.js, then mix.sh.
