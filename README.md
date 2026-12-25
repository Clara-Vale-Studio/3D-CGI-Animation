# 3D CGI Animation Skill

[Download the ZIP at Clara Vale Studio](https://claravale.studio/skills/3d-cgi-animation#get-top) · [Watch the 54-second film](https://claravale.studio/skills/3d-cgi-animation/the-knock.mp4) · [Install from GitHub](#1-install-once) · [Story guide](references/story.md)

Turn an idea or a script into a narrated 3D short with **Codex, Claude Code or Google Antigravity**. Python directs a rigged character in Blender, times each shot to the narration, mixes piano and sound effects, and exports a vertical MP4 with optional captions.

<p align="center">
  <img src="docs/shot-2.jpg" width="23%" alt="Leo arrives at the hotel">
  <img src="docs/shot-3.jpg" width="23%" alt="Leo reaches for the door handle">
  <img src="docs/shot-1.jpg" width="23%" alt="The sound wakes Leo at night">
  <img src="docs/shot-4.jpg" width="23%" alt="A phone records the door from inside">
</p>

**The Knock in Room 7** · Original fiction · 53.8 seconds · 720 × 1280 · 24 fps

> At exactly two thirteen every morning, someone knocked on the door of room seven. Three times. But the hallway camera never showed anyone outside.

The [sample episode](assets/episode.json) includes 18 timed narration segments, a complete Blender set, character and camera scripts, a piano cue and synthesized Foley. The installer downloads the matching avatar and walk cycle directly from their publisher. After setup, the sample uses the recorded voice and needs no API key or agent account.

## Install with a prompt

Give this prompt to an agent with local terminal access.

> Install https://github.com/Clara-Vale-Studio/3D-CGI-Animation for my current agent. Read README.md and NOTICE, check the dependencies, preserve existing projects, then run the matching installer. Render The Knock in Room 7 and show me the finished MP4 and review sheet.

## 1. Install once

Use macOS or Linux with Bash, Blender 5.3 and an EEVEE-capable graphics device, Python 3.12 with venv, Node.js 20+ and npm, curl, FFmpeg and ffprobe. FFmpeg needs the libx264 encoder. Allow several GB of free disk space for rendered frames. Setup needs internet access.

On a Mac with Homebrew, install missing tools as needed.

```bash
brew install python@3.12 node ffmpeg
brew install --cask blender
```

Use the Blender executable on your PATH, the standard macOS app location or set `BLENDER` to an absolute executable path. The sample was tested on Blender 5.3 for macOS.

- **ZIP** · [Get the free ZIP](https://claravale.studio/skills/3d-cgi-animation#get-top), enter your email, unzip the archive and open a terminal in the folder containing `install.sh`. Run one command from the table below.
- **GitHub** · Clone the project. The example below selects Codex. Replace the last command for a different agent.

```bash
git clone https://github.com/Clara-Vale-Studio/3D-CGI-Animation.git
cd 3D-CGI-Animation
bash install.sh codex
```

| Command | Destination |
| --- | --- |
| `bash install.sh codex` | Studio and `~/.agents/skills/3d-cgi-animation` |
| `bash install.sh claude` | Studio and `~/.claude/skills/3d-cgi-animation` |
| `bash install.sh both` | One studio with both agent registrations |
| `bash install.sh antigravity` | Studio with a workspace skill under `.agents/skills/3d-cgi-animation` |
| `bash install.sh studio` | Standalone CLI and [SKILL.md](SKILL.md) |

The installer creates **~/3d-cgi-animation-studio**, installs dependencies locally, and verifies both sample downloads by SHA-256. It refuses to overwrite an existing studio or selected registration. Pass a new path as the second argument to choose another studio. If setup fails before registration, correct the reported error and repeat the install with a fresh studio path.

## 2. Render the included film

```bash
cd ~/3d-cgi-animation-studio
bash scripts/local.sh projects/knock
```

Open **projects/knock/film.mp4**. The project also contains `script.md`, `AfterHours.blend`, the insert scripts, `mix.wav` and `review.jpg`. Keep the scripts beside the blend file. They build the prop close-ups and reaction shots at render time.

For a smaller test, run the following in the studio. This creates a separate project, reads the cached narration and renders stills into `projects/test/proof/`.

```bash
bash scripts/local.sh projects/test --stage init
bash scripts/local.sh projects/test --stage voice
bash scripts/local.sh projects/test --stage proof
```

## 3. Make your own film

Open the studio in a fresh agent session. Try this prompt.

> Use 3d-cgi-animation to make a 45-second mystery about a hotel clock that loses one minute each night. Start a new project. Show one clue before the reveal, animate the explanation, use Edge TTS and quiet piano, render a vertical MP4 and review the result.

For an existing script, attach it and ask the agent to preserve it. The CLI renders a directed project. A new story needs its own cut map and often new Blender code for the setting and movements. See the [production recipe](references/production.md) for the project format, stage commands and debugging.

### Sound and captions

- New narration sends the script text to Microsoft Edge TTS. Choose a compatible voice in `episode.json`. The bundled example uses Christopher at +8%.
- The piano starts with the voice, initially 17 dB below narration by RMS. Music drops under the knocks. Adjust `music.relative_db`, provide your own `music.file`, or set `"music": false`.
- Set `"captions": false` to remove captions. After audio mix or caption changes, run `bash scripts/local.sh projects/knock --stage edit` to reuse the rendered frames.
- After changing narration, refresh the voice stage and match the shot lengths to the new timeline. Use a fresh project when changing scene code to avoid stale frame caches.

## License and credits

Original code is available under [Apache 2.0](LICENSE). Read [NOTICE](NOTICE) before using the third-party assets. The [Ready Player Me walk](https://github.com/readyplayerme/animation-library/blob/master/LICENSE.md) is for Ready Player Me avatars only. The installer retrieves it and the [Visage example character](https://github.com/readyplayerme/visage/tree/adf92f2c8abf0934e35bf8976904b0967b40ffff) from upstream. Do not redistribute the downloaded animation data. Check the applicable terms before using third-party content in your own release.

[Clara Vale Studio](https://claravale.studio/skills/3d-cgi-animation) · [All free animation skills](https://claravale.studio/skills) · [Roblox Animation](https://claravale.studio/skills/roblox-animation) · [3D Stickman Animation](https://claravale.studio/skills/3d-stickman-animation)
