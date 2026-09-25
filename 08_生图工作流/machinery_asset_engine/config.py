# -*- coding: utf-8 -*-
"""Visual system and layout constants for the machinery asset engine."""

import os
from PIL import ImageFont

CANVAS_SIZE = (1000, 1000)
SAFE_MARGIN = 56
CONTENT_TOP = 92
CONTENT_BOTTOM = 936

COLORS = {
    "paper": "#F7F5F0",
    "paper_warm": "#EEEAE2",
    "white": "#FFFFFF",
    "ink": "#17202B",
    "ink_soft": "#4B5563",
    "muted": "#7C8794",
    "line": "#D8D5CF",
    "blue": "#176B87",
    "blue_soft": "#DCECF1",
    "orange": "#D9682D",
    "orange_soft": "#F3DFD2",
    "dark": "#17202B",
    "success": "#2F7D62",
    "dimension": "#B64536",
}

FONT_DIR = "C:/Windows/Fonts"


def _font_path(candidates):
    for name in candidates:
        path = os.path.join(FONT_DIR, name)
        if os.path.exists(path):
            return path
    return None


def get_font(size=20, bold=False, condensed=False, mono=False):
    """Use installed Windows fonts with predictable fallbacks."""
    if mono:
        candidates = ["consolab.ttf", "lucon.ttf"] if bold else ["consola.ttf", "lucon.ttf"]
    elif condensed:
        candidates = ["ARIALNB.TTF", "arialbd.ttf"] if bold else ["ARIALN.TTF", "arial.ttf"]
    else:
        candidates = ["segoeuib.ttf", "arialbd.ttf"] if bold else ["segoeui.ttf", "arial.ttf"]
    path = _font_path(candidates)
    return ImageFont.truetype(path, size) if path else ImageFont.load_default()


def get_cjk_font(size=20, bold=False):
    candidates = ["MSYHBD.TTC", "msyhbd.ttc"] if bold else ["MSYH.TTC", "msyh.ttc"]
    path = _font_path(candidates)
    return ImageFont.truetype(path, size) if path else get_font(size, bold)
