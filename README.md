# ARX-7 Arbalest · 强弩《初次接触》

**[English](README.en.md) · [日本語](README.ja.md) · [下载 Blender 工程](https://github.com/SeaserL/arx-7-arbalest-blender/releases/download/v1.0.0/Arbalest-Blender-4.5.7z) · [观看版 MP4](https://github.com/SeaserL/arx-7-arbalest-blender/releases/download/v1.0.0/Arbalest-First-Contact-1920.mp4) · [4K 原片](https://github.com/SeaserL/arx-7-arbalest-blender/releases/download/v1.0.0/Arbalest-First-Contact-4K.mp4)**

如果坐进《全金属狂潮》的强弩，从驾驶员的眼睛里会看到什么？

[![强弩在整备库待机、后颈开舱、驾驶员进入座舱和机械手试动的动画片段](docs/images/first-contact.gif)](https://github.com/SeaserL/arx-7-arbalest-blender/releases/tag/v1.0.0)

强弩单膝落地，头颈向前翻开。驾驶员沿栈桥靠近，双手撑住舱沿，滑入座椅。舱盖合上时，主屏上的景象接管整个视野。起身后，驾驶员低头试动五指，握拳、松开，再抬头看向远处。

这段 **53.5 秒**的非官方同人短片用 Blender 4.5 LTS 和 Cycles 制作。仓库提供机体的程序化建模与动作源码，完整的可编辑场景、声音和影片放在 [Releases](https://github.com/SeaserL/arx-7-arbalest-blender/releases/latest)。

*Full Metal Panic! · ARX-7 Arbalest · Blender mecha animation · First-person cockpit boarding · フルメタル・パニック！ アーバレスト · 驚爆危機*

## 下载与打开

| 文件 | 内容 | 体积 |
| --- | --- | ---: |
| [Arbalest-Study.blend](https://github.com/SeaserL/arx-7-arbalest-blender/releases/download/v1.0.0/Arbalest-Study.blend) | 仅机体和动作，直接用 Blender 打开 | 1.9 MB |
| [Blender 工程](https://github.com/SeaserL/arx-7-arbalest-blender/releases/download/v1.0.0/Arbalest-Blender-4.5.7z) | 机体、驾驶员、座舱、整备库、动画、屏幕序列与混音 | 285 MB |
| [4K 母片](https://github.com/SeaserL/arx-7-arbalest-blender/releases/download/v1.0.0/Arbalest-First-Contact-4K.mp4) | 3840 × 1728，适合查看面甲、指节和仪表特写 | 347 MB |
| [2560 宽屏版](https://github.com/SeaserL/arx-7-arbalest-blender/releases/download/v1.0.0/Arbalest-First-Contact-2560.mp4) | 2560 × 1152 | 105 MB |
| [轻量播放版](https://github.com/SeaserL/arx-7-arbalest-blender/releases/download/v1.0.0/Arbalest-First-Contact-1920.mp4) | 1920 × 864 | 64 MB |

三个视频版本均保留 20∶9 原构图、24 fps、九个章节、英文配音和画面内中文字幕。[简体中文字幕](subtitles/zh-Hans.srt) · [English subtitles](subtitles/en.srt) · [日本語字幕](subtitles/ja.srt) · [SHA-256 校验值](https://github.com/SeaserL/arx-7-arbalest-blender/releases/download/v1.0.0/SHA256SUMS.txt)

1. 下载上表中的 **Blender 工程**。GitHub 的源码压缩包只包含代码和预览。
2. 用 7-Zip 等工具完整解压，预留约 1.3 GB。保持 `Arbalest.blend` 和 `Displays/` 在同一目录。
3. 用 Blender 4.5 LTS 打开工程。空格播放，数字键盘 0 切换摄影机，F12 渲染当前帧。无需安装插件。

静态纹理和混音已打包。四组屏幕序列共 5,136 张图片，移动工程时请一并保留。成片的调色、光晕、取景叠图、视线衔接和字幕在后期完成，单帧渲染会与电影画面有所区别。

## 镜头与关键帧

| 整备库 · 第 44 帧 | 面甲 · 第 165 帧 |
| --- | --- |
| ![整备库全身](docs/images/hangar.jpg) | ![强弩头部与绿色光学传感器](docs/images/head.jpg) |
| **单膝落地 · 第 333 帧** | **后颈入口 · 第 420 帧** |
| ![单膝跪地](docs/images/kneel.jpg) | ![后颈开舱](docs/images/hatch.jpg) |
| **第一人称登机 · 第 526 帧** | **驾驶舱 · 第 655 帧** |
| ![驾驶员登机](docs/images/boarding.jpg) | ![座舱屏幕与双手控制器](docs/images/cockpit.jpg) |
| **试动手指 · 第 1034 帧** | **回到平视 · 第 1262 帧** |
| ![机体手指检查](docs/images/hand.jpg) | ![视线回正](docs/images/horizon.jpg) |

## 从代码生成会动的强弩

[直接打开独立机体文件](https://github.com/SeaserL/arx-7-arbalest-blender/releases/download/v1.0.0/Arbalest-Study.blend) 或运行脚本自行生成。下图来自独立机体文件。

| 站立姿态 | 单膝落地 |
| --- | --- |
| ![独立模型的全身比例](docs/images/study-63.jpg) | ![独立模型的落膝姿态](docs/images/study-334.jpg) |

要研究外甲建模、膝关节逆向运动学和手指的动作，可以在仓库根目录运行下面的命令。需要 Blender 4.5 LTS，命令中的 `blender` 可替换为本机可执行文件的路径。

```sh
blender --background --factory-startup --python-exit-code 1 --python scripts/build_arbalest.py -- --output Arbalest-Study.blend
```

生成的独立练习场景使用固定摄影机、程序化材质和简化布光，包含 1,284 帧的下跪、开舱、起身与手指试动。完整的驾驶员视角和电影场景请从上方下载。

- [头部与面甲](animation/head.py) · [胸肩装甲](animation/torso.py) · [手部关节](animation/hands.py)
- [足部接地与膝关节求解](animation/pose.py) · [手腕轨迹与逐指弯曲](animation/hand_test.py)
- [制作笔记与渲染实测](docs/production.md) · [工程完整性检查](scripts/check_scene.py) · [参考资料与署名](CREDITS.md)

## 关于作品

本项目由 [SeaserL](https://github.com/SeaserL) 构思和指导，使用 OpenAI Codex 辅助编写建模、动画和后期脚本。机体外形参考动画设定与实体模型。驾驶舱布局、整备库和镜头调度包含创作性改编。本片为非官方同人创作，原作名称、角色和机体设计的相关权利归各自权利人所有。仓库未授予整套作品的通用开源或商业使用许可。
