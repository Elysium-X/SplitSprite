# SplitSprite 🧩🐍

SplitSprite helps you slice a sprite sheet into icon files quickly ⚡

## What You Get 🎁

* `split.py` -> transparent output (background removal + center-fit) 🧼✨
* `split_no_transparency.py` -> non-transparent output (center-fit) 🖼️
* `config.py` -> developer-only tuning file ⚙️

## Quick Start 🚀

If you are a non-developer, you can skip `config.py` and run as-is 👍

1. Install dependency 📦:

```powershell
pip install Pillow
```

2. Open terminal in project folder 💻:

```powershell
cd path\to\SplitSprite
```

3. Run one script ▶️

Transparent version 🧊:

```powershell
python split.py
python split.py fruit.jpg
```

Non-transparent version 🖼️:

```powershell
python split_no_transparency.py
python split_no_transparency.py fruit.jpg
```

Default input is `fruit.jpg` 🍎

## Output Folders 📂

* Transparent output: `icons_32x32` 🧊
* Non-transparent output: `icons_32x32_nontransparent` 🖼️

These folders are sample outputs after execution and represent the nearest default result 🎯
You can improve results further by tuning settings in `config.py` ⚙️

## How It Works ⚙️

* Splits source image into a grid (`8 x 6` by default) 🔲
* Detects content per cell using border-connected background detection 🧠
* Uses center-fit and centroid-based centering for better placement 🎯
* Exports `icon_01.png`, `icon_02.png`, etc. 📤

## Developer Config (Optional) 🧑‍💻

All advanced settings are in `config.py` 📄

Main config objects:

* `TRANSPARENT_CONFIG`
* `NON_TRANSPARENT_CONFIG`

Useful keys 🔑:

* `cols`, `rows`
* `target_size` (example: `(256, 256)`)
* `output_folder`
* `auto.background_tolerance`
* `auto.crop_padding`
* `auto.min_content_pixels`
* `auto.anchor` (`"center"` or `"bottom"`)
* `auto.center_mode` (`"centroid"` or `"bbox"`)

Advanced grid (for sheets with margins/gaps) 🧱:

* `advanced_grid.enabled`
* `advanced_grid.start_x`, `advanced_grid.start_y`
* `advanced_grid.cell_width`, `advanced_grid.cell_height`
* `advanced_grid.gap_x`, `advanced_grid.gap_y`

Per-icon final nudges 🎛️:

* `advanced_adjustments.enabled = True`
* `advanced_adjustments.per_icon_offset = {27: (-1, 0), 30: (1, 0)}`

## Troubleshooting 🛠️

* `No module named PIL` -> run `pip install Pillow` 📦
* `Could not find 'fruit.jpg'` -> place image beside scripts or pass filename 📁
* `python is not recognized` -> try `py split.py` 🐍
* Results look off -> keep defaults first, then tune `config.py` ⚙️

## Notes 📝

* `config.py` is for developers 👨‍💻
* Non-developers can ignore config and use defaults 👍
