# ARX-7 アーバレスト ― 初めての搭乗

[简体中文](README.md) · [English](README.en.md) · [Blender シーンをダウンロード](https://github.com/SeaserL/arx-7-arbalest-blender/releases/download/v1.0.0/Arbalest-Blender-4.5.7z) · [動画を見る](https://github.com/SeaserL/arx-7-arbalest-blender/releases/download/v1.0.0/Arbalest-First-Contact-1920.mp4)

『フルメタル・パニック！』のアーム・スレイブ、ARX-7 アーバレストに乗り込む瞬間を、搭乗者の目線で描いた非公式のファンムービーです。

[![格納庫のアーバレストと搭乗シーン](docs/images/first-contact.gif)](https://github.com/SeaserL/arx-7-arbalest-blender/releases/latest)

片膝をついた機体が頭部を前に倒すと、首の後ろにハッチが開きます。タラップから身を乗り出し、両手を縁にかけて操縦席へ。ハッチが閉まると、正面モニターの映像が視界いっぱいに広がります。立ち上がり、右手の指を一本ずつ動かし、拳を握ってから開き、ゆっくりと正面に視線を戻します。

## ダウンロード

| ファイル | 内容 | サイズ |
| --- | --- | ---: |
| [Arbalest-Study.blend](https://github.com/SeaserL/arx-7-arbalest-blender/releases/download/v1.0.0/Arbalest-Study.blend) | 外装と動作のみ。直接開ける練習用シーン | 1.9 MB |
| [Blender 4.5 LTS シーン](https://github.com/SeaserL/arx-7-arbalest-blender/releases/download/v1.0.0/Arbalest-Blender-4.5.7z) | 機体、操縦席、搭乗者、格納庫、カメラ、モニター映像、音声 | 285 MB |
| [4K 版](https://github.com/SeaserL/arx-7-arbalest-blender/releases/download/v1.0.0/Arbalest-First-Contact-4K.mp4) | 3840 × 1728 | 347 MB |
| [中画質版](https://github.com/SeaserL/arx-7-arbalest-blender/releases/download/v1.0.0/Arbalest-First-Contact-2560.mp4) | 2560 × 1152 | 105 MB |
| [軽量版](https://github.com/SeaserL/arx-7-arbalest-blender/releases/download/v1.0.0/Arbalest-First-Contact-1920.mp4) | 1920 × 864 | 64 MB |

本編は 53.5 秒、24 fps。英語音声、簡体字中国語の焼き込み字幕付きです。[日本語字幕（SRT）](subtitles/ja.srt) は動画プレーヤーで別途読み込めます。

## Blender で開く

1. [リリースページ](https://github.com/SeaserL/arx-7-arbalest-blender/releases/latest)から拡張子が `.7z` のファイルをダウンロードし、すべて展開します。展開後は約 1.3 GB です。
2. `Arbalest.blend` と `Displays/` を同じフォルダーに置いたまま、Blender 4.5 LTS で開きます。テクスチャと音声は内蔵、4 面のモニター映像は連番 PNG です。
3. スペースキーで再生、テンキーの 0 でカメラ視点に切り替え、F12 で現在のフレームをレンダリングできます。

| 搭乗 · 526 フレーム | 操縦席 · 655 フレーム |
| --- | --- |
| ![ハッチからの搭乗](docs/images/boarding.jpg) | ![操縦席のモニターとグリップ](docs/images/cockpit.jpg) |
| **右手の動作確認 · 1034 フレーム** | **正面に戻る視線 · 1262 フレーム** |
| ![右手の指](docs/images/hand.jpg) | ![格納庫の外の景色](docs/images/horizon.jpg) |

色調整、光学効果、視界表示、字幕は映像の仕上げ段階で追加しています。シーン単体のレンダリングとは見え方が異なります。

## 外装と関節の動きをコードから生成する

[生成済みの練習用ファイル](https://github.com/SeaserL/arx-7-arbalest-blender/releases/download/v1.0.0/Arbalest-Study.blend)も用意しました。

| 直立 | 片膝立ち |
| --- | --- |
| ![外装の全身像](docs/images/study-63.jpg) | ![膝の動き](docs/images/study-334.jpg) |

リポジトリのルートで次のコマンドを実行します。Blender 本体以外の追加パッケージは不要です。

```sh
blender --background --factory-startup --python-exit-code 1 --python scripts/build_arbalest.py -- --output Arbalest-Study.blend
```

このスクリプトは固定カメラで機体の動きを観察できる練習用シーンを生成します。[脚の逆運動学](animation/pose.py)と[手首・指のモーション](animation/hand_test.py)を収録しています。操縦席や一人称のカメラワークを含む本編のシーンには、上記の `.7z` をご利用ください。

[参考資料・クレジット](CREDITS.md) · [制作ノート](docs/production.md) · [チェックサム](https://github.com/SeaserL/arx-7-arbalest-blender/releases/download/v1.0.0/SHA256SUMS.txt)

原作および機体デザインに関する権利は各権利者に帰属します。公式作品ではありません。作品全体に対する包括的なオープンソースライセンスや商用利用許諾は付与していません。
