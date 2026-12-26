# GLOW UP (2D cartoon series)

Tito, el chico más feo del pueblo, quiere conquistar a Luna. Cada short es UN DÍA: cambia UNA cosa,
y la gente decide en los comentarios qué cambia en el siguiente.

    python glowup2d/make.py ep1              -> glowup2d/out/ep1/ep1.mp4 (1080x1920)
    python glowup2d/make.py ep1 --preview    half size, quick
    python glowup2d/make.py ep1 --sheet      one picture per shot (out/ep1/sheet.png)

Needs: pip install pycairo kokoro-onnx soundfile numpy pillow, and ffmpeg.
Voice: Kokoro (free, offline), Spanish voice em_alex (change with --voice em_santa or ef_dora).

| file | what |
|---|---|
| `gfx.py` | shapes, captions, stickers, the top counters (EPISODIO / GLOW UP / LUNA) |
| `chars.py` | Tito (every ugly feature can be turned off; outfits shirt / gym / party), Luna, Bruno, gym props |
| `scenes.py` | places: bedroom, street, hallway, bathroom, sunset, gym, party, night kitchen; calendar, scale, pizza |
| `episodes/ep1.py` | the story: sentences, shots, sounds, counters |
| `make.py` | voice, captions, sound mix, music, video |

## Series log
| ep | what changed | GLOW UP | LUNA |
|---|---|---|---|
| 1 | se bañó (adiós suciedad y moscas) | 10% | 5% |
| 2 | un día de gimnasio: adiós panza, salen cuadritos (rival: Bruno) | 25% | 5% |
| 3 | granos: pasta de dientes, hielo, rutina; el grano jefe sale volando a la frente de Bruno (narrador más lento) | 40% | 12% |
| 4 | dientes: de verdes a sonrisa perfecta (limpieza, frenillos, blanqueamiento); Luna bota los libros (aún más lento) | 55% | 22% |
| 5 | uniceja: cera y pinza, cejas suaves; duelo de cejas con Bruno | 70% | 32% |
| 6 | papada fuera (se nota la mandíbula); Bruno le pone el pie, leche en el vestido, Luna rompe la invitación. Final = decisión (perdón / enfrentar / video) | 80% | 0% |
| 7 | buscó el video: el pie de Bruno; Luna pide perdón y pega la invitación; Bruno rojo; mandíbula súper marcada | 90% | 45% |
| 8 | barba: revienta globos, la máquina explota, cinta + grito, barbería (Santa Claus), zas zas zas; nido en la barba de Bruno; "¡qué suave!" | 95% | 60% |

## Quality layer (episode 2 on)
60 fps, cel shading and floor shadows, blurred backgrounds in close-ups, keyword zoom punches, whip/zoom/drop
transitions, sectioned music (hype / sad / build / drop / calm) that ducks under the voice, loudness -14 LUFS,
captions snapped to the pauses in the voice. Episode files can set SPEED, GAP, MUSIC_GAIN, VIGNETTE, music_sections().
