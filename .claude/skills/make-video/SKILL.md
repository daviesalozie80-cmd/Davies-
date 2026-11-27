---
name: make-video
description: Turn a title, script and voiceover into a finished YouTube video in the channel's documentary editing style (3D globe, 3D maps, charts, document close-ups, AI character shots, cinematic grade, music and effects). Use when the user asks to make, edit, render or preview a video, or invokes /make-video.
---

This repository contains the Video Studio plugin. Read
`plugins/video-studio/skills/make-video/SKILL.md` and follow it exactly, with
one substitution: wherever it says `${CLAUDE_PLUGIN_ROOT}`, use
`plugins/video-studio` (relative to the repository root), so the engine is
`plugins/video-studio/studio/make_video.py`.
