# Roblox short video toolkit

Everything you uploaded, unpacked in one place for later use.

| Folder | What it is | Use it for |
|---|---|---|
| `kits/Roblox_Animation/` | blocky-3d-story-video skill + 10 CC0 sounds | **Main pipeline**: narrated blocky/Roblox-style story Shorts (Three.js + Remotion) |
| `blocky-studio/` | ready studio made from it (deps installed) | where those videos get made |
| `maven-3d-v2-skill_3/` | Maven 3D v2 ("Roblox v2" kit) | harbour/canal horror, creatures, English or Arabic |
| `opuscar-main/` | lemo-opuscar | video directing, styles, voice and music tools |
| `shotcraft-main/` | video-shotcraft | Remotion shot cards, beat sync, sound-effect alignment |
| `pixelfx-main/` | pixelfx | pixel and visual effects for overlays/transitions |
| `manim-main_1/` | Manim | animated text, diagrams and title cards |
| `librosa-main/` | librosa | music beat detection, to cut on the beat |
| `react-three-rapier-main/` | 3D physics for React Three Fiber | ragdolls, falls, physics gags |
| `mcp-for-blender-main/` | Blender MCP server | driving Blender (needs Blender on a machine) |

The two uploaded `maven-3d-v2-skill` zips were identical, so only one copy was kept.

## Rendering in this cloud sandbox
- Add `--gl=swangle --browser-executable=/opt/pw-browsers/headless_shell_as_downloaded/chrome-headless-shell` to `remotion render` and `remotion still` (there is no GPU, and Remotion's own browser download is blocked).
- The `align.py` speech model comes from huggingface.co, which is blocked here. For test voices use `scripts/test_voice.py` (espeak-ng, exact word timings).

## Layout
- `kits/`: every upload, unpacked (open the Kit folders from here)
- `blocky-studio/`: studio for the Roblox-style pipeline. Run `npm install` and `python -m venv .venv && .venv/bin/pip install -r requirements.txt` after cloning
- `skills/`: the five Claude skills. Copy them into `~/.claude/skills/` to use them
