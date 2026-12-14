# 制作笔记 · Production notes

## 从驾驶员的双手到机体的手

第一个关键动作是驾驶员把手撑在舱口。落座时，两手对准控制器。舱盖闭合后，机载画面依照座舱主屏四角的位置逐步扩展到整个画面。强弩起身后，镜头跟随右手，五指错开时间弯曲，再一起握拳、松开。最后收手，视线回到林线。

The shot starts with a physical point of contact. After the pilot takes the controls, the head camera feed on the instrument panel expands into the pilot's field of view. The right hand enters the frame, flexes and drops away. The camera settles on the tree line.

| Scene · 镜头 | Seconds | Blender frame range |
| --- | ---: | ---: |
| Hangar · 整备库 | 0.00 | 1–126 |
| Optics · 头部近景 | 5.25 | 127–198 |
| Kneel · 单膝落地 | 8.25 | 199–348 |
| Hatch · 后颈开舱 | 14.50 | 349–444 |
| Boarding · 登机 | 18.50 | 445–618 |
| Controls · 接管 | 25.75 | 619–792 |
| Rise · 起身 | 33.00 | 793–944 |
| Fingers · 试动手指 | 39.33 | 945–1166 |
| Horizon · 平视 | 48.58 | 1167–1284 |

## Two ways to explore · 工程与源码

The [release scene](https://github.com/SeaserL/arx-7-arbalest-blender/releases/latest) is the editable production timeline. It has 2,391 objects and 178 actions. The 78 static maps and stereo mix are embedded. To check the extracted scene from the repository root, replace the path below with your own.

```sh
blender --background --factory-startup --disable-autoexec --python-exit-code 1 /path/to/Arbalest.blend --python scripts/check_scene.py
```

The [standalone builder](../scripts/build_arbalest.py) uses the exterior and motion routines from the film. It runs entirely inside Blender without network access or external Python packages. The studio version contains 867 objects and 57 actions. It omits the interior and pilot, uses Blender's built-in font and replaces external material maps with procedural noise.

- [Geometry utilities](../animation/kit.py) build layered armor from cross-sections, beveled panels and small mechanical parts.
- [Body pose](../animation/pose.py) derives each knee from a target ankle and a pole direction. The sole's lowest projected point constrains the foot height.
- [Dorsal hatch](../animation/rear.py) moves the head and neck with the upper shell. The two pairs of struts track the hinge travel.
- [Hand test](../animation/hand_test.py) solves the wrist trajectory, blends arm orientations and offsets the finger curls. The builder bakes the poses into Blender animation curves.

## Render timings · 渲染实测

Blender 4.5.10 LTS · Cycles · Radeon RX 9070 XT · HIP · 24 fps · 16-bit RGB PNG

| Active picture | Mean per frame | Estimated render for 1,332 images |
| --- | ---: | ---: |
| 3840 × 1728 | 23.32 s | 8 h 38 min |
| 2560 × 1152 | 11.03 s | 4 h 05 min |
| 1920 × 864 | 6.73 s | 2 h 30 min |

These estimates use 20 paired shot samples and the final 28–36 sample budgets, adaptive threshold 0.045, minimum 8 samples and denoising. The scene opens with a separate 48-sample preset. The original production also used higher sample budgets on some shots. Its 1,332 images took 10 h 53 min in total, including 48 overlapping display and transition frames beyond the 1,284 final frames. Numbers include image saving and exclude post-production.

表中按各镜头原始帧数加权。保留原来的 20∶9 构图，在 Blender 内直接降低渲染尺寸能显著节省时间。三个公开播放版本均从 4K 母片制作。完整工程保留可编辑机位与场景，最终取景叠图、屏幕衔接、调色和字幕在场景之外完成。
