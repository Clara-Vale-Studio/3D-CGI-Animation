# Production recipe

Work in a new directory. The example uses Blender 5.3 EEVEE with a GPU, Python 3.12 with edge-tts and NumPy, Node with @napi-rs/canvas, FFmpeg and FFprobe. Blender needs access to the local graphics device. Set BLENDER if the executable is not in PATH or /Applications/Blender.app. Use an existing environment when practical. Keep local runtime dependencies outside the skill.

Install once as described in [README](../README.md). From the studio folder choose a new project.

    P=projects/my-short
    bash scripts/local.sh "$P" --stage init

Edit the copied project before rendering a new story. To reproduce the original demo unchanged, the all stage also initializes a non-existent project.

    bash scripts/local.sh "$P" --stage voice
    bash scripts/local.sh "$P" --stage proof
    bash scripts/local.sh "$P" --stage render
    bash scripts/local.sh "$P" --stage edit
    bash scripts/local.sh "$P" --stage check

The voice stage sends only narration, voice and rate to Edge TTS. Repeated voice requests reuse a local cache keyed by text, voice and rate. Output includes script.md, voice/timeline.json, AfterHours.blend, PNG sequences, mix.wav, film.mp4 and review.jpg. The blend file contains the base set and character animation. Insert cameras and props are reconstructed by Python on each pass. When changing a scene, use a new project or move its old generated frames and saved blend aside first. The example skips existing frames for resumable renders. The proof pass covers inserts. Inspect body poses using the timeline markers in the base blend before a long render. Blender may require GPU access outside an isolated shell. Avoid software fallbacks that silently replace animated shots with stills.

## Episode contract

- episode.json has title, genre, voice, rate, shots, cuts, renderers, security and optional captions. Each shot is [unique_name, narration, pause_seconds, optional_sound]. Built-in sound names are knock and click. Customize scripts/sound.py in a working copy for other sound events. It mixes Foley with the synthesized track, with a quiet instrumental bed by default.
- The edited output uses 720 × 1280 at 24 fps. The actor stack uses 1-based actor/0001.png through 0312.png. Other sequences use zero-based shots/NAME-0000.png. A shot uses its namesake sequence unless it has cuts. Every cut is [cumulative_end_fraction, source_name, first_frame, last_frame]. End at 1.0. Use several cuts when a shot needs inserts. Retime or extend motion when the new narration is much longer than its source.
- For a custom episode adapt room.py (geometry, rig, contact poses and shot markers) and supply per-episode Python renderers. Run them after the base blend loads. Read the project path after -- in sys.argv. Follow mystery.py for timed inserts, desk.py for reusing objects and reaction.py for head and eye animation. These examples are coupled to the room set. Replace the renderers list when changing environments. The camera animation must be cleared before overriding a camera in an insert. Clear animated visibility before hiding a character. Use the same door hinge and prop scale across angles.
- If using a different rig, map rest rotations before applying walk data. Check missing eyes, self-intersections, planted feet, fingers and pillow placement. The example hand follows the lever approximately. There is no finger collision solver or cloth simulation. Do not rely on the template alone to solve new interactions.
- security is a list of shots receiving the sample surveillance overlay. Remove it for other stories. Set captions to false for a clean frame. For non-Latin scripts select a suitable installed GAME_FONT. The demo groups Edge word events in short phrases and highlights the active word. Preview legibility, word timing and vertical safe areas.

## Sample assets

Setup fetches the Ready Player Me demo avatar and matching walk directly from the publisher. Read [NOTICE](../NOTICE) before using these files or publishing projects. Keep the downloaded GLBs and packed animation data out of shared archives.

## Music

The bundled original felt-piano cue starts with narration. In episode.json set music.relative_db for the RMS offset from speech before ducking (default -17 dB). Lower the number for quieter music. music.duck_db gives extra attenuation at knock events. List near-silent shot names under music.quiet_shots. Use "music": false for Foley and narration alone. To change the score, set music.file to a local project-relative audio file. Generate a story-specific track with Sound for a different mood. The mixer trims short projects and overlaps passages for long ones. Check joins by ear. Run --stage edit after music changes.
