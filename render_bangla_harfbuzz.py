"""
Bangla Text Renderer with HarfBuzz Shaping
===========================================

This script properly renders Bangla text including complex juktoborno (conjunct characters)
using HarfBuzz for text shaping. This is the correct approach for complex scripts.

Features:
- Proper Bengali text shaping with HarfBuzz
- Supports conjunct characters (যুক্তাক্ষর/juktoborno)
- Multiple color combinations
- Variable letter spacing
- Font style variations (Regular, Bold, Italic, BoldItalic)
- Supersampling for high-quality output

Requirements:
    pip install freetype-py uharfbuzz fonttools pillow

Usage:
    python render_bangla_harfbuzz.py
"""

import re
import json
import hashlib
import random
from pathlib import Path

import freetype
import uharfbuzz as hb
from PIL import Image
from fontTools.ttLib import TTFont


PROJECT_DIR = Path(__file__).parent
WORDS_JSON = PROJECT_DIR / "words.json"
FONTS_DIR = PROJECT_DIR / "fonts_extracted"
OUT_DIR = PROJECT_DIR / "output_harfbuzz"

# Color combinations (text_color, background_color, tag)
COLOR_COMBINATIONS = [
    # Classic White Variations
    ((0, 0, 0), (255, 255, 255), "black_white"),
    ((40, 40, 40), (255, 255, 255), "darkgray_white"),
    ((60, 60, 60), (255, 255, 255), "mediumgray_white"),
    ((80, 80, 80), (255, 255, 255), "gray_white"),
    
    # Off-White / Gray Paper
    ((0, 0, 0), (245, 245, 245), "black_offwhite"),
    ((50, 50, 50), (240, 240, 240), "gray_lightgray"),
    ((10, 10, 10), (200, 200, 200), "black_graybg"),
    
    # Cream / Book Paper
    ((0, 0, 0), (250, 248, 240), "black_cream"),
    ((40, 40, 40), (250, 250, 240), "darkgray_cream"),
    ((30, 30, 30), (245, 235, 210), "darkgray_oldpaper"),
    
    # Yellow / Newspaper
    ((0, 0, 0), (255, 255, 220), "black_lightyellow"),
    ((50, 50, 50), (240, 240, 200), "gray_newspaper"),
]

# Letter spacing range (in pixels)
LETTER_SPACING_MIN = -1
LETTER_SPACING_MAX = 4

# Padding for final image
PADDING_PX = 10

# Supersampling factor (4x for quality)
SS = 4

# Font size
BASE_FONT_SIZE = 60

# Faux styles
GENERATE_FAUX_STYLES = True
FAUX_BOLD_PX = 2
FAUX_ITALIC_SHEAR = 0.22


def safe_name(s: str, max_len: int = 60) -> str:
    """Create filesystem-safe name."""
    s = re.sub(r"[^\w\u0980-\u09FF]+", "_", s, flags=re.UNICODE).strip("_")
    return s[:max_len] if len(s) > max_len else s


def short_hash(text: str, n: int = 8) -> str:
    """Generate short hash of text."""
    return hashlib.md5(text.encode("utf-8")).hexdigest()[:n]


def load_words(path: Path) -> list[str]:
    """Load words from JSON file."""
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, list):
        words = data
    elif isinstance(data, dict) and "words" in data:
        words = data["words"]
    else:
        raise ValueError("words.json must be a list OR {'words':[...]}")
    
    words = [w.strip() for w in words if isinstance(w, str) and w.strip()]
    if not words:
        raise ValueError("No valid words found in words.json.")
    return words


def list_font_files(font_dir: Path) -> list[Path]:
    """List all font files from Unicode subfolders only."""
    if not font_dir.exists():
        return []
    
    font_files = []
    for family_dir in font_dir.iterdir():
        if not family_dir.is_dir():
            continue
        
        unicode_dir = family_dir / "Unicode"
        if unicode_dir.exists() and unicode_dir.is_dir():
            font_files.extend([
                p for p in unicode_dir.iterdir() 
                if p.is_file() and p.suffix.lower() in (".ttf", ".otf")
            ])
    
    return sorted(font_files)


def get_name_string(tt: TTFont, name_id: int) -> str | None:
    """Extract name string from font."""
    for rec in tt["name"].names:
        if rec.nameID != name_id:
            continue
        try:
            return rec.toUnicode()
        except Exception:
            try:
                return str(rec.string, errors="ignore")
            except Exception:
                pass
    return None


def extract_family_and_style(font_path: Path) -> tuple[str, str]:
    """Extract font family and style."""
    try:
        tt = TTFont(str(font_path), lazy=True)
        family = get_name_string(tt, 1) or font_path.stem
        subfam = (get_name_string(tt, 2) or "Regular").strip()
        tt.close()
    except Exception:
        family, subfam = font_path.stem, "Regular"
    
    family = family.strip()
    s = subfam.lower()
    is_bold = ("bold" in s) or ("demi" in s) or ("black" in s) or ("heavy" in s)
    is_italic = ("italic" in s) or ("oblique" in s)
    
    if is_bold and is_italic:
        style = "BoldItalic"
    elif is_bold:
        style = "Bold"
    elif is_italic:
        style = "Italic"
    else:
        style = "Regular"
    
    return family, style


def hb_shape(font_bytes: bytes, text: str, font_px: int, letter_spacing: int = 0) -> list[tuple[int, float, float, float, float]]:
    """
    Shape text using HarfBuzz.
    
    This is the KEY function that properly handles Bengali conjuncts (juktoborno).
    HarfBuzz does proper script shaping which character-by-character rendering cannot do.
    """
    hb_face = hb.Face(font_bytes)
    hb_font = hb.Font(hb_face)
    
    # Use supersampled size for hb scale
    size_26_6 = int((font_px * SS) * 64)
    hb_font.scale = (size_26_6, size_26_6)
    
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    
    # Force Bengali script - critical for proper conjunct rendering
    buf.direction = "ltr"
    buf.script = "Beng"
    buf.language = "bn"
    
    # Shape the text - this handles all the complex conjunct logic
    hb.shape(hb_font, buf)
    
    # Apply letter spacing at supersampled scale
    letter_spacing_ss = letter_spacing * SS
    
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


def compute_bbox(ft_face: freetype.Face, glyphs) -> tuple[float, float, float, float]:
    """Compute bounding box for shaped glyphs."""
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


def font_supports_bengali(font_path: Path) -> bool:
    """Check if font supports Bengali script."""
    try:
        font_bytes = font_path.read_bytes()
        face = freetype.Face(str(font_path))
        face.set_pixel_sizes(0, 64)
        
        sample = "বাংলা"
        glyphs = hb_shape(font_bytes, sample, 64, 0)
        if not glyphs:
            return False
        gids = [g[0] for g in glyphs]
        zero_ratio = sum(1 for gid in gids if gid == 0) / max(1, len(gids))
        return zero_ratio < 0.5
    except Exception:
        return False


def render_mask_fitted(font_path: Path, text: str, font_px: int, letter_spacing: int = 0) -> Image.Image:
    """Render text mask with proper Bengali shaping."""
    font_bytes = font_path.read_bytes()
    ft_face = freetype.Face(str(font_path))
    ft_face.set_pixel_sizes(0, font_px * SS)
    
    # Shape text using HarfBuzz - handles conjuncts
    glyphs = hb_shape(font_bytes, text, font_px, letter_spacing)
    min_x, min_y, max_x, max_y = compute_bbox(ft_face, glyphs)
    
    # Calculate canvas size
    text_w_ss = max_x - min_x
    text_h_ss = max_y - min_y
    padding_ss = PADDING_PX * SS
    
    cw_ss = int(text_w_ss + 2 * padding_ss)
    ch_ss = int(text_h_ss + 2 * padding_ss)
    
    mask_ss = Image.new("L", (cw_ss, ch_ss), 0)
    
    # Position text
    origin_x = padding_ss - min_x
    origin_y = padding_ss - min_y
    
    pen_x, pen_y = 0.0, 0.0
    
    # Render each shaped glyph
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
    final_w = cw_ss // SS
    final_h = ch_ss // SS
    mask = mask_ss.resize((final_w, final_h), resample=Image.LANCZOS)
    return mask


def apply_faux_bold(mask: Image.Image, strength_px: int) -> Image.Image:
    """Apply faux bold effect."""
    if strength_px <= 0:
        return mask
    base = mask.copy()
    for dx in range(1, strength_px + 1):
        base.paste(mask, (dx, 0), mask)
    return base


def apply_faux_italic(mask: Image.Image, shear: float) -> Image.Image:
    """Apply faux italic effect."""
    if abs(shear) < 1e-6:
        return mask
    w, h = mask.size
    xshift = abs(shear) * h
    new_w = int(w + xshift)
    if shear > 0:
        matrix = (1, shear, -xshift, 0, 1, 0)
    else:
        matrix = (1, shear, 0, 0, 1, 0)
    return mask.transform((new_w, h), Image.AFFINE, matrix, resample=Image.BICUBIC, fillcolor=0)


def compose_text_on_bg(mask: Image.Image, fg_color: tuple[int, int, int], bg_color: tuple[int, int, int]) -> Image.Image:
    """Compose text with colors."""
    bg = Image.new("RGB", mask.size, bg_color)
    fg = Image.new("RGB", mask.size, fg_color)
    return Image.composite(fg, bg, mask)


def build_font_index(font_files: list[Path]) -> dict[str, dict[str, Path]]:
    """Build font family index."""
    index: dict[str, dict[str, Path]] = {}
    for fp in font_files:
        fam, sty = extract_family_and_style(fp)
        index.setdefault(fam, {})
        if sty not in index[fam]:
            index[fam][sty] = fp
    return index


def save_single_variant(out_dir: Path, family: str, style: str, idx: int, word: str, base_mask: Image.Image, letter_spacing: int):
    """Save rendered image with random colors."""
    fam_dir = out_dir / safe_name(family)
    sty_dir = fam_dir / style
    sty_dir.mkdir(parents=True, exist_ok=True)
    
    base = f"{idx:05d}__{safe_name(word)}__{short_hash(word)}"
    
    # Randomly select color combination
    fg_color, bg_color, color_tag = random.choice(COLOR_COMBINATIONS)
    
    # Compose with colors
    rgb = compose_text_on_bg(base_mask, fg_color, bg_color)
    
    # Save
    filename = f"{base}__ls{letter_spacing}__{color_tag}.png"
    rgb.save(sty_dir / filename)


def generate_for_font_family(words: list[str], family: str, style_map: dict[str, Path], out_dir: Path):
    """Generate images for one font family."""
    base_font = style_map.get("Regular") or next(iter(style_map.values()), None)
    if base_font is None:
        return
    
    if not font_supports_bengali(base_font):
        print(f"[SKIP] {family}: no Bengali support")
        return
    
    print(f"[Processing] {family}")
    
    for i, word in enumerate(words):
        try:
            # Random letter spacing for this word
            letter_spacing = random.randint(LETTER_SPACING_MIN, LETTER_SPACING_MAX)
            
            # Regular
            reg_font = style_map.get("Regular", base_font)
            reg_mask = render_mask_fitted(reg_font, word, BASE_FONT_SIZE, letter_spacing)
            save_single_variant(out_dir, family, "Regular", i, word, reg_mask, letter_spacing)
            
            # Bold
            if "Bold" in style_map:
                bold_mask = render_mask_fitted(style_map["Bold"], word, BASE_FONT_SIZE, letter_spacing)
            else:
                bold_mask = apply_faux_bold(reg_mask, FAUX_BOLD_PX) if GENERATE_FAUX_STYLES else reg_mask
            save_single_variant(out_dir, family, "Bold", i, word, bold_mask, letter_spacing)
            
            # Italic
            if "Italic" in style_map:
                it_mask = render_mask_fitted(style_map["Italic"], word, BASE_FONT_SIZE, letter_spacing)
            else:
                it_mask = apply_faux_italic(reg_mask, FAUX_ITALIC_SHEAR) if GENERATE_FAUX_STYLES else reg_mask
            save_single_variant(out_dir, family, "Italic", i, word, it_mask, letter_spacing)
            
            # BoldItalic
            if "BoldItalic" in style_map:
                bi_mask = render_mask_fitted(style_map["BoldItalic"], word, BASE_FONT_SIZE, letter_spacing)
            else:
                bi_mask = reg_mask
                if GENERATE_FAUX_STYLES:
                    bi_mask = apply_faux_bold(bi_mask, FAUX_BOLD_PX)
                    bi_mask = apply_faux_italic(bi_mask, FAUX_ITALIC_SHEAR)
            save_single_variant(out_dir, family, "BoldItalic", i, word, bi_mask, letter_spacing)
            
        except Exception as e:
            print(f"[WARN] {family} word='{word}' failed: {e}")


def main():
    """Main rendering pipeline."""
    print("=" * 60)
    print("Bangla Text Renderer with HarfBuzz Shaping")
    print("=" * 60)
    
    words = load_words(WORDS_JSON)
    font_files = list_font_files(FONTS_DIR)
    
    if not font_files:
        raise FileNotFoundError(f"No .ttf/.otf found in {FONTS_DIR}")
    
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    idx = build_font_index(font_files)
    
    print(f"\nConfiguration:")
    print(f"  Fonts: {len(font_files)} files")
    print(f"  Families: {len(idx)} unique families")
    print(f"  Words: {len(words)} words")
    print(f"  Colors: {len(COLOR_COMBINATIONS)} combinations")
    print(f"  Letter Spacing: {LETTER_SPACING_MIN} to {LETTER_SPACING_MAX}px")
    print(f"  Output: {OUT_DIR.resolve()}")
    print(f"\nExpected images: {len(idx)} families × {len(words)} words × 4 styles")
    print("=" * 60)
    print()
    
    for family, style_map in idx.items():
        generate_for_font_family(words, family, style_map, OUT_DIR)
    
    print(f"\n{'=' * 60}")
    print("✅ Done! Images with proper juktoborno rendering saved.")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    main()
