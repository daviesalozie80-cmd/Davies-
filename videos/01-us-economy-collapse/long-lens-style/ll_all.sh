#!/bin/bash
cd /tmp/claude-0/s/015275511889/scratchpad/op
printf "%s\n" opening ch1 ch2 ch3 ch4 ch5 ch6 end | xargs -P 3 -I{} sh -c 'python3 ll_render.py {} ll_{}_silent.mp4 > ll_{}.log 2>&1; echo {} finished'
