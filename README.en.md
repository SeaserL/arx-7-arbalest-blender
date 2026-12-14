# ARX-7 Arbalest — First Contact

**[简体中文](README.md) · [日本語](README.ja.md) · [Editable Blender scene](https://github.com/SeaserL/arx-7-arbalest-blender/releases/download/v1.0.0/Arbalest-Blender-4.5.7z) · [Watch the short](https://github.com/SeaserL/arx-7-arbalest-blender/releases/download/v1.0.0/Arbalest-First-Contact-1920.mp4) · [4K master](https://github.com/SeaserL/arx-7-arbalest-blender/releases/download/v1.0.0/Arbalest-First-Contact-4K.mp4)**

What would it feel like to climb into the Arbalest from *Full Metal Panic!*?

[![Arbalest lowers its head, the pilot boards and the fingers flex](docs/images/first-contact.gif)](https://github.com/SeaserL/arx-7-arbalest-blender/releases/latest)

The machine kneels and the hatch opens behind its neck. You brace against the rim and drop into the seat. As the hatch closes, the view on the cockpit display fills your field of vision. You stand, test each finger, close your hand, and look back up.

This unofficial Blender fan film runs **53.5 seconds at 24 fps**. The repository contains a procedural mecha builder and motion study. The [release](https://github.com/SeaserL/arx-7-arbalest-blender/releases/latest) contains the complete production scene and finished film.

## Get the files

| Download | Contents | Size |
| --- | --- | ---: |
| [Arbalest-Study.blend](https://github.com/SeaserL/arx-7-arbalest-blender/releases/download/v1.0.0/Arbalest-Study.blend) | Animated exterior only, ready to open | 1.9 MB |
| [Blender 4.5 LTS scene](https://github.com/SeaserL/arx-7-arbalest-blender/releases/download/v1.0.0/Arbalest-Blender-4.5.7z) | Editable model, pilot, cockpit, hangar, camera animation, four display sequences and stereo mix | 285 MB |
| [4K master](https://github.com/SeaserL/arx-7-arbalest-blender/releases/download/v1.0.0/Arbalest-First-Contact-4K.mp4) | 3840 × 1728 | 347 MB |
| [Medium](https://github.com/SeaserL/arx-7-arbalest-blender/releases/download/v1.0.0/Arbalest-First-Contact-2560.mp4) | 2560 × 1152 | 105 MB |
| [Lightweight](https://github.com/SeaserL/arx-7-arbalest-blender/releases/download/v1.0.0/Arbalest-First-Contact-1920.mp4) | 1920 × 864 | 64 MB |

The three videos share a 20∶9 frame, nine chapters, English dialogue and burned-in Simplified Chinese subtitles. [English SRT](subtitles/en.srt) · [中文 SRT](subtitles/zh-Hans.srt) · [日本語字幕](subtitles/ja.srt) · [SHA-256 checksums](https://github.com/SeaserL/arx-7-arbalest-blender/releases/download/v1.0.0/SHA256SUMS.txt)

Extract the entire **.7z** archive with 7-Zip or a compatible extractor. Allow 1.3 GB for the extracted files. Keep `Displays/` next to `Arbalest.blend`. The four cockpit displays read 5,136 PNGs from that folder. Static textures and sound are packed.

Open the file in Blender 4.5 LTS. Press Space to play, Numpad 0 for the camera and F12 to render. No add-ons are required. Grading, optical effects, viewfinder graphics, the display handover and subtitles were added in post.

| Hangar · frame 44 | Helmet · frame 165 |
| --- | --- |
| ![Full-body view in the hangar](docs/images/hangar.jpg) | ![Helmet and optical sensors](docs/images/head.jpg) |
| **Boarding · frame 526** | **Cockpit · frame 655** |
| ![Pilot crossing the hatch](docs/images/boarding.jpg) | ![Cockpit controls](docs/images/cockpit.jpg) |
| **Hand calibration · frame 1034** | **Horizon · frame 1262** |
| ![Articulated right hand](docs/images/hand.jpg) | ![Level view of the tree line](docs/images/horizon.jpg) |

## Build a motion study from source

[Download the ready-to-open study](https://github.com/SeaserL/arx-7-arbalest-blender/releases/download/v1.0.0/Arbalest-Study.blend) or generate it from source. Both images below are from the study file.

| Standing | Kneeling |
| --- | --- |
| ![Standing motion study](docs/images/study-63.jpg) | ![Kneeling motion study](docs/images/study-334.jpg) |

Run this command from the repository root with Blender 4.5 LTS on your PATH. The script creates a new file and refuses to overwrite an existing one.

```sh
blender --background --factory-startup --python-exit-code 1 --python scripts/build_arbalest.py -- --output Arbalest-Study.blend
```

The standalone study uses a fixed camera, procedural materials and studio lighting. Scrub the 1,284-frame timeline to inspect the foot placement, neck hatch, rise and articulated hand. The film's cockpit and first-person camera are in the complete download.

Start with the [assembly script](scripts/build_arbalest.py), [leg IK](animation/pose.py), [hand geometry](animation/hands.py) or [wrist and finger animation](animation/hand_test.py). See the [production notes](docs/production.md) for shot timing and performance, and [credits](CREDITS.md) for sources and rights.

Directed by [SeaserL](https://github.com/SeaserL) with OpenAI Codex assisting with procedural modeling, animation and post-production scripts. This is an independent fan interpretation. The original work and designs belong to their respective owners. No blanket open-source or commercial license is granted for the project.
