"""
HarfBuzz-based text rendering utilities for complex scripts like Bengali.

This module provides text shaping and rendering using HarfBuzz and FreeType,
which properly handles conjunct characters (juktoborno) and other complex
script features that PIL's simple text rendering cannot handle.
"""

from typing import Tuple, Union, Optional
from pathlib import Path

import numpy as np
from PIL import Image
from PIL.Image import Image as PILImage

try:
    import freetype
    import uharfbuzz as hb
    HARFBUZZ_AVAILABLE = True
except ImportError:
    HARFBUZZ_AVAILABLE = False
    freetype = None
    hb = None

from loguru import logger


def is_harfbuzz_available() -> bool:
    """Check if HarfBuzz rendering is available."""
    return HARFBUZZ_AVAILABLE


def transparent_img(size: Tuple[int, int]) -> PILImage:
    """
    Create a transparent RGBA image.
    
    Args:
        size: (width, height)
    
    Returns:
        PILImage: Transparent RGBA image
    """
    return Image.new("RGBA", (size[0], size[1]), (255, 255, 255, 0))


def hb_shape(
    font_bytes: bytes,
    text: str,
    font_px: int,
    letter_spacing: int = 0,
    script: str = "Beng",
    language: str = "bn",
    direction: str = "ltr",
    supersampling: int = 4
) -> list:
    """
    Shape text using HarfBuzz.
    
    Args:
        font_bytes: Font file content as bytes
        text: Text to shape
        font_px: Font size in pixels
        letter_spacing: Additional spacing between characters (in pixels)
        script: Script tag (e.g., "Beng" for Bengali, "Deva" for Devanagari)
        language: Language tag (e.g., "bn" for Bengali)
        direction: Text direction ("ltr" or "rtl")
        supersampling: Supersampling factor for better quality
    
    Returns:
        List of tuples: (glyph_id, x_advance, y_advance, x_offset, y_offset)
    """
    if not HARFBUZZ_AVAILABLE:
        raise ImportError("HarfBuzz and FreeType are required. Install: pip install freetype-py uharfbuzz")
    
    hb_face = hb.Face(font_bytes)
    hb_font = hb.Font(hb_face)
    
    # Use supersampled size for hb scale (26.6 fixed-point)
    size_26_6 = int((font_px * supersampling) * 64)
    hb_font.scale = (size_26_6, size_26_6)
    
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    
    # Set script properties
    buf.direction = direction
    buf.script = script
    buf.language = language
    
    hb.shape(hb_font, buf)
    
    # Apply letter spacing at supersampled scale
    letter_spacing_ss = letter_spacing * supersampling
    
    out = []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        gid = info.codepoint
        out.append((
            gid,
            (pos.x_advance / 64.0) + letter_spacing_ss,
            (pos.y_advance / 64.0),
            (pos.x_offset / 64.0),
            (pos.y_offset / 64.0),
        ))
    return out


def compute_bbox(ft_face, glyphs) -> Tuple[float, float, float, float]:
    """
    Compute the bounding box of shaped glyphs.
    
    Args:
        ft_face: FreeType face object
        glyphs: List of shaped glyphs from hb_shape()
    
    Returns:
        Tuple[float, float, float, float]: (min_x, min_y, max_x, max_y)
    """
    pen_x, pen_y = 0.0, 0.0
    min_x, min_y = 1e9, 1e9
    max_x, max_y = -1e9, -1e9
    
    for gid, x_adv, y_adv, x_off, y_off in glyphs:
        ft_face.load_glyph(gid, freetype.FT_LOAD_DEFAULT)
        g = ft_face.glyph
        m = g.metrics
        
        bx = m.horiBearingX / 64.0
        by = m.horiBearingY / 64.0
        bw = m.width / 64.0
        bh = m.height / 64.0
        
        gx0 = pen_x + x_off + bx
        gy0 = pen_y + y_off - by
        gx1 = gx0 + bw
        gy1 = gy0 + bh
        
        min_x = min(min_x, gx0)
        min_y = min(min_y, gy0)
        max_x = max(max_x, gx1)
        max_y = max(max_y, gy1)
        
        pen_x += x_adv
        pen_y += y_adv
    
    if min_x > max_x:
        return 0, 0, 1, 1
    return min_x, min_y, max_x, max_y


def render_text_mask_harfbuzz(
    font_path: Union[str, Path],
    text: str,
    font_px: int,
    text_color: Tuple[int, int, int, int] = (0, 0, 0, 255),
    letter_spacing: int = 0,
    script: str = "Beng",
    language: str = "bn",
    direction: str = "ltr",
    supersampling: int = 4,
    padding_px: int = 10
) -> PILImage:
    """
    Render text mask using HarfBuzz for proper complex script shaping.
    
    This function properly handles conjunct characters (juktoborno) and other
    complex script features that PIL's simple text rendering cannot handle.
    
    Args:
        font_path: Path to font file
        text: Text to render
        font_px: Font size in pixels (at normal scale)
        text_color: RGBA color tuple
        letter_spacing: Additional spacing between characters (in pixels)
        script: Script tag (e.g., "Beng" for Bengali, "Deva" for Devanagari)
        language: Language tag (e.g., "bn" for Bengali)
        direction: Text direction ("ltr" or "rtl")
        supersampling: Supersampling factor for better quality
        padding_px: Padding around text in pixels
    
    Returns:
        PILImage: RGBA image with rendered text mask
    """
    if not HARFBUZZ_AVAILABLE:
        raise ImportError("HarfBuzz and FreeType are required. Install: pip install freetype-py uharfbuzz")
    
    font_path = Path(font_path)
    font_bytes = font_path.read_bytes()
    
    # Initialize FreeType face
    ft_face = freetype.Face(str(font_path))
    ft_face.set_pixel_sizes(0, font_px * supersampling)
    
    # Shape text with HarfBuzz
    glyphs = hb_shape(font_bytes, text, font_px, letter_spacing, script, language, direction, supersampling)
    
    # Compute bounding box
    min_x, min_y, max_x, max_y = compute_bbox(ft_face, glyphs)
    
    # Calculate canvas size with padding
    text_w_ss = max_x - min_x
    text_h_ss = max_y - min_y
    padding_ss = padding_px * supersampling
    
    cw_ss = int(text_w_ss + 2 * padding_ss)
    ch_ss = int(text_h_ss + 2 * padding_ss)
    
    # Create supersampled mask
    mask_ss = Image.new("L", (cw_ss, ch_ss), 0)
    
    # Position text with padding
    origin_x = padding_ss - min_x
    origin_y = padding_ss - min_y
    
    pen_x, pen_y = 0.0, 0.0
    
    # Render each glyph
    for gid, x_adv, y_adv, x_off, y_off in glyphs:
        ft_face.load_glyph(gid, freetype.FT_LOAD_DEFAULT)
        ft_face.glyph.render(freetype.FT_RENDER_MODE_NORMAL)
        
        bmp = ft_face.glyph.bitmap
        w, h = bmp.width, bmp.rows
        if w == 0 or h == 0:
            pen_x += x_adv
            pen_y += y_adv
            continue
        
        left = ft_face.glyph.bitmap_left
        top = ft_face.glyph.bitmap_top
        
        x = int(round(origin_x + pen_x + x_off + left))
        y = int(round(origin_y + pen_y + y_off - top))
        
        glyph_img = Image.frombytes("L", (w, h), bytes(bmp.buffer))
        mask_ss.paste(glyph_img, (x, y), glyph_img)
        
        pen_x += x_adv
        pen_y += y_adv
    
    # Downsample to normal size
    final_w = cw_ss // supersampling
    final_h = ch_ss // supersampling
    mask = mask_ss.resize((final_w, final_h), resample=Image.LANCZOS)
    
    # Convert grayscale mask to RGBA with text color
    text_mask = Image.new("RGBA", (final_w, final_h), (255, 255, 255, 0))
    
    # Apply text color
    mask_np = np.array(mask)
    rgba_np = np.zeros((final_h, final_w, 4), dtype=np.uint8)
    rgba_np[:, :, 0] = text_color[0]
    rgba_np[:, :, 1] = text_color[1]
    rgba_np[:, :, 2] = text_color[2]
    # Use mask as alpha channel, scaled by text_color alpha
    rgba_np[:, :, 3] = (mask_np * (text_color[3] / 255.0)).astype(np.uint8)
    
    text_mask = Image.fromarray(rgba_np, 'RGBA')
    
    return text_mask


def draw_text_on_bg_harfbuzz(
    font_path: Union[str, Path],
    text: str,
    font_size: int,
    text_color: Tuple[int, int, int, int] = (0, 0, 0, 255),
    char_spacing: Union[float, int] = 0,
    script: str = "Beng",
    language: str = "bn",
    direction: str = "ltr",
    supersampling: int = 4,
    padding_px: int = 10
) -> PILImage:
    """
    Draw text on transparent background using HarfBuzz.
    
    This is a wrapper function that provides an interface similar to
    the PIL-based draw_text_on_bg but uses HarfBuzz for proper
    complex script rendering.
    
    Args:
        font_path: Path to font file
        text: Text to render
        font_size: Font size in pixels
        text_color: RGBA color tuple
        char_spacing: Character spacing (normalized or pixels)
        script: Script tag (e.g., "Beng" for Bengali)
        language: Language tag (e.g., "bn" for Bengali)
        direction: Text direction ("ltr" or "rtl")
        supersampling: Supersampling factor for quality
        padding_px: Padding around text
    
    Returns:
        PILImage: RGBA image with rendered text
    """
    # Convert normalized spacing to pixels if needed
    if isinstance(char_spacing, float) and 0 <= char_spacing <= 1:
        letter_spacing = int(char_spacing * font_size)
    else:
        letter_spacing = int(char_spacing)
    
    return render_text_mask_harfbuzz(
        font_path=font_path,
        text=text,
        font_px=font_size,
        text_color=text_color,
        letter_spacing=letter_spacing,
        script=script,
        language=language,
        direction=direction,
        supersampling=supersampling,
        padding_px=padding_px
    )


def detect_script(text: str) -> Optional[str]:
    """
    Detect the script of text based on Unicode ranges.
    
    Args:
        text: Text to analyze
    
    Returns:
        str: Script tag (e.g., "Beng", "Deva", "Arab") or None
    """
    if not text:
        return None
    
    # Define Unicode ranges for different scripts
    script_ranges = {
        "Beng": (0x0980, 0x09FF),  # Bengali
        "Deva": (0x0900, 0x097F),  # Devanagari
        "Arab": (0x0600, 0x06FF),  # Arabic
        "Taml": (0x0B80, 0x0BFF),  # Tamil
        "Telu": (0x0C00, 0x0C7F),  # Telugu
        "Knda": (0x0C80, 0x0CFF),  # Kannada
        "Mlym": (0x0D00, 0x0D7F),  # Malayalam
        "Sinh": (0x0D80, 0x0DFF),  # Sinhala
        "Thai": (0x0E00, 0x0E7F),  # Thai
        "Mymr": (0x1000, 0x109F),  # Myanmar
    }
    
    # Count characters in each script
    script_counts = {script: 0 for script in script_ranges.keys()}
    
    for char in text:
        code_point = ord(char)
        for script, (start, end) in script_ranges.items():
            if start <= code_point <= end:
                script_counts[script] += 1
                break
    
    # Return script with most characters
    if sum(script_counts.values()) == 0:
        return None
    
    return max(script_counts, key=script_counts.get)
