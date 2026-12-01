# Audio credits

All files are CC0 (public domain), downloaded from opengameart.org on 2026-11-12, except `music-egypt.mp3`, `music-daiviet.mp3` and `music-china.mp3`.

| Files | Original | Author | Source |
|---|---|---|---|
| `step0-3`, `land`, `draw`, `hit`, `fall` | `footstep00-03`, `bookPlace1`, `drawKnife1`, `chop`, `dropLeather` | Kenney (kenney.nl) | https://opengameart.org/content/50-rpg-sound-effects |
| `check`, `promote`, `gameover` | `jingles_HIT00`, `HIT07`, `HIT15` | Kenney (kenney.nl) | https://opengameart.org/content/85-short-music-jingles |
| `select`, `error` | `click_001`, `error_004` | Kenney (kenney.nl) | https://opengameart.org/content/interface-sounds |
| `music.mp3` | `The_Old_Tower_Inn.mp3` | RandomMind | https://opengameart.org/content/medieval-the-old-tower-inn |
| `music-egypt.mp3` | `Desert Mystic3.mp3` | PolygonDan | https://opengameart.org/content/desertmystic-dynastic-egyptian-theme-cc0 |
| `music-daiviet.mp3` | (none: generated) | "Trống cơm", dân ca Bắc Bộ (the 1973 sheet credits Y Vân) | `scripts/music/daiviet.py` |
| `music-china.mp3` | (none: generated) | "Mo Li Hua" (茉莉花), Chinese folk song, as printed by John Barrow (1804) | `scripts/music/china.py` |

`music.mp3` was re-encoded from the original on 2026-11-13, to halve the download:
`ffmpeg -i The_Old_Tower_Inn.mp3 -map 0:a -c:a libmp3lame -b:a 128k -ac 2 -ar 44100 -id3v2_version 3 music.mp3`

`music-egypt.mp3` was downloaded on 2026-12-01 (CC0 on the page; the note in the download says it is free to use
with no licence restriction, and the files' artist tag reads KageEx). It was re-encoded the same way and made 8.9 dB
quieter, to the loudness of `music.mp3`, so the crossfade between the two does not jump:
`ffmpeg -i "Desert Mystic3.mp3" -map 0:a -af volume=-8.9dB -c:a libmp3lame -b:a 128k -ac 2 -ar 44100 -id3v2_version 3 music-egypt.mp3`

`music-daiviet.mp3` is "Trống cơm", a song of northern Vietnam, arranged for this game and synthesised by
`scripts/music/daiviet.py` (numpy); no one else's recording or arrangement is used. Most sources give it as a folk
song (dân ca Bắc Bộ). The 1973 Saigon sheet its melody was transcribed from (Sơn Châu press, permit
2165-PTUDV/KBCNT/KSALP of 18-6-1973) credits Y Vân with music and lyrics; the project's owner chose to use it on
2026-12-01 knowing this, and if Y Vân's heirs object this file and this note are replaced. It is not music of the
Trần era. `npm run music:daiviet` generates it and encodes it with the command above, at the integrated loudness of
`music.mp3` (measured with ffmpeg's `ebur128`).

`music-china.mp3` is "Mo Li Hua" (茉莉花), a Chinese folk song, arranged for this game and synthesised by
`scripts/music/china.py` (numpy); no one else's recording or arrangement is used. The melody is the one John Barrow
printed in *Travels in China* (London, 1804), page 316, which is in the public domain; it is not the version sung
today. It is a song of the Qing era, not music of the Qin or Han. `npm run music:china` generates it and encodes it
with the command above, at the integrated loudness of `music.mp3`.
