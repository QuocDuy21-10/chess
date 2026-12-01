# Audio credits

All files are CC0 (public domain), downloaded from opengameart.org on 2026-11-12, except `music-egypt.mp3`.

| Files | Original | Author | Source |
|---|---|---|---|
| `step0-3`, `land`, `draw`, `hit`, `fall` | `footstep00-03`, `bookPlace1`, `drawKnife1`, `chop`, `dropLeather` | Kenney (kenney.nl) | https://opengameart.org/content/50-rpg-sound-effects |
| `check`, `promote`, `gameover` | `jingles_HIT00`, `HIT07`, `HIT15` | Kenney (kenney.nl) | https://opengameart.org/content/85-short-music-jingles |
| `select`, `error` | `click_001`, `error_004` | Kenney (kenney.nl) | https://opengameart.org/content/interface-sounds |
| `music.mp3` | `The_Old_Tower_Inn.mp3` | RandomMind | https://opengameart.org/content/medieval-the-old-tower-inn |
| `music-egypt.mp3` | `Desert Mystic3.mp3` | PolygonDan | https://opengameart.org/content/desertmystic-dynastic-egyptian-theme-cc0 |

`music.mp3` was re-encoded from the original on 2026-11-13, to halve the download:
`ffmpeg -i The_Old_Tower_Inn.mp3 -map 0:a -c:a libmp3lame -b:a 128k -ac 2 -ar 44100 -id3v2_version 3 music.mp3`

`music-egypt.mp3` was downloaded on 2026-12-01 (CC0 on the page; the note in the download says it is free to use
with no licence restriction, and the files' artist tag reads KageEx). It was re-encoded the same way and made 8.9 dB
quieter, to the loudness of `music.mp3`, so the crossfade between the two does not jump:
`ffmpeg -i "Desert Mystic3.mp3" -map 0:a -af volume=-8.9dB -c:a libmp3lame -b:a 128k -ac 2 -ar 44100 -id3v2_version 3 music-egypt.mp3`
