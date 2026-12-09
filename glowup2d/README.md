# GLOW UP (2D cartoon series)

Tito, el chico más feo del pueblo, quiere conquistar a Luna. En cada episodio cambia UNA cosa,
y la gente decide en los comentarios qué cambia en el siguiente.

    python glowup2d/make.py ep1              -> glowup2d/out/ep1/ep1.mp4 (1080x1920)
    python glowup2d/make.py ep1 --preview    half size, quick
    python glowup2d/make.py ep1 --sheet      one picture per shot (out/ep1/sheet.png)

Needs: pip install pycairo kokoro-onnx soundfile numpy pillow, and ffmpeg.
Voice: Kokoro (free, offline), Spanish voice em_alex (change with --voice em_santa or ef_dora).

| file | what |
|---|---|
| `gfx.py` | shapes, captions, stickers, the top counters (EPISODIO / GLOW UP / LUNA) |
| `chars.py` | Tito (every ugly feature can be turned off: pimples, unibrow, bags, chin, belly, dirty...) and Luna |
| `scenes.py` | places: bedroom, street, school hallway, bathroom, sunset, sunburst |
| `episodes/ep1.py` | the story: sentences, shots, sounds, counters |
| `make.py` | voice, captions, sound mix, music, video |

## Series log
| ep | what changed | GLOW UP | LUNA |
|---|---|---|---|
| 1 | se bañó (adiós suciedad y moscas) | 10% | 5% |
