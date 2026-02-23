# How To Run

## Default (Recommended)

1. Install dependency:
```powershell
pip install Pillow
```

2. Open terminal in project folder:
```powershell
cd path\\to\\SplitSprite
```

3. Run one script:

Transparent output:
```powershell
python split.py
python split.py fruit.jpg
```

Non-transparent output:
```powershell
python split_no_transparency.py
python split_no_transparency.py fruit.jpg
```

Default input file is `fruit.jpg`.

## Advanced (Optional)

Only for developers who need precise geometry. Edit `config.py` (inside `TRANSPARENT_CONFIG` or `NON_TRANSPARENT_CONFIG`).

### Custom grid geometry
```python
"advanced_grid": {
    "enabled": True,
    "start_x": 0,
    "start_y": 0,
    "cell_width": 256,
    "cell_height": 256,
    "gap_x": 0,
    "gap_y": 0,
}
```

### Other useful tuning
- `target_size` (for example `(256, 256)`)
- `auto.background_tolerance`
- `auto.crop_padding`
- `auto.anchor` (`"center"` or `"bottom"`)
- `auto.center_mode` (`"centroid"` or `"bbox"`)

### Per-icon final nudges
```python
"advanced_adjustments": {
    "enabled": True,
    "per_icon_offset": {27: (-1, 0), 30: (1, 0)}
}
```

