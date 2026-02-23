from copy import deepcopy

# Developer config file.
# Non-developers can ignore this file and run the scripts with default settings.
# Edit values below only if you need custom slicing behavior.


BASE_CONFIG = {
    "cols": 8,
    "rows": 6,
    "target_size": (32, 32),
    "default_input": "fruit.jpg",
    "auto": {
        "background_tolerance": 28,
        "crop_padding": 4,
        "min_content_pixels": 16,
        "anchor": "center",  # center | bottom
        "center_mode": "centroid",  # centroid | bbox
    },
    "advanced_grid": {
        "enabled": False,
        "start_x": 0,
        "start_y": 0,
        "cell_width": None,
        "cell_height": None,
        "gap_x": 0,
        "gap_y": 0,
    },
    "advanced_adjustments": {
        "enabled": False,
        # Optional per-icon pixel nudges after auto-centering: {1: (x, y), 2: (x, y), ...}
        "per_icon_offset": {},
    },
}


TRANSPARENT_CONFIG = deepcopy(BASE_CONFIG)
TRANSPARENT_CONFIG["output_folder"] = "icons_32x32"


NON_TRANSPARENT_CONFIG = deepcopy(BASE_CONFIG)
NON_TRANSPARENT_CONFIG["output_folder"] = "icons_32x32_nontransparent"

