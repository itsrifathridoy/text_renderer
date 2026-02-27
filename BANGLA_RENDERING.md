# Bangla Text Rendering - Juktoborno Support

## The Problem

**Simple character-by-character rendering does NOT work for Bangla** because of **juktoborno** (যুক্তাক্ষর - conjunct characters).

### Examples of Juktoborno:
- ক্ক (k + k) 
- ক্ষ (k + sh)
- জ্ঞ (j + n)
- ন্দ্র (n + d + r)
- স্ত্র (s + t + r)

These are NOT just two characters placed side by side. They form **new glyphs** that require proper **text shaping**.

## Two Rendering Approaches

### 1. Simple text_renderer (Previous)
**Location:** `main.py` with `example_data/example.py`

**How it works:**
- Renders each Unicode character individually
- Places them next to each other
- **PROBLEM:** Cannot handle juktoborno properly

**Use for:**
- Simple scripts (English, Arabic numbers)
- When you don't need conjuncts
- Quick prototyping

### 2. HarfBuzz Renderer (NEW - Proper Solution)
**Location:** `render_bangla_harfbuzz.py`

**How it works:**
- Uses **HarfBuzz** for text shaping
- Properly renders complex scripts
- **Handles juktoborno correctly**
- Sets `script="Beng"` for Bengali

**Use for:**
- ✅ Bangla with juktoborno
- ✅ Any complex script (Devanagari, Arabic, etc.)
- ✅ Production-quality datasets

## Installation

```bash
# For simple text_renderer
pip install -r requirements.txt

# For HarfBuzz renderer (additional packages)
pip install freetype-py uharfbuzz fonttools pillow
```

## Usage

### Option 1: Simple Renderer (No Juktoborno)
```bash
python main.py --config example_data/example.py --dataset img --num_processes 2 --log_period 10
```

**Output:** `example_data/output/`
- Fast generation
- Simple word lists
- NO proper juktoborno

### Option 2: HarfBuzz Renderer (WITH Juktoborno) ✅
```bash
python render_bangla_harfbuzz.py
```

**Output:** `output_harfbuzz/`
- Proper Bengali shaping
- Juktoborno rendered correctly
- Multiple color combinations
- Variable letter spacing
- Font style variations

## Key Differences

| Feature | Simple Renderer | HarfBuzz Renderer |
|---------|----------------|-------------------|
| Juktoborno | ❌ No | ✅ Yes |
| Text Shaping | Character-by-character | Proper script shaping |
| Complex Scripts | ❌ Limited | ✅ Full support |
| Speed | Fast | Moderate |
| Dependencies | Basic | freetype + harfbuzz |
| Best For | English, simple text | Bangla, Devanagari, Arabic |

## What is HarfBuzz?

**HarfBuzz** is an industry-standard text shaping engine used by:
- Chrome/Firefox browsers
- Android/iOS
- Microsoft Office
- Adobe apps

It understands how to:
1. Take Unicode text: `ক্ষ` (U+0995 U+09CD U+09B7)
2. Look up font's shaping rules
3. Produce correct glyph: single ক্ষ glyph (not 3 separate characters)

## Example Words with Juktoborno

Create `words.json` with words like:
```json
{
  "words": [
    "বাংলাদেশ",      // Contains ং (anusvara)
    "স্বাধীনতা",      // স্ব (s + wa)
    "প্রকৃতি",       // প্র (p + ra)
    "চূড়ান্ত",       // ড়, ন্ত
    "রক্তক্ষয়ী",     // ক্ত, ক্ষ, য়
    "গ্রন্থাগার",     // গ্র, ন্থ
    "দ্রুত",         // দ্র (d + ra)
    "ক্ষেত্র"        // ক্ষ, ত্র
  ]
}
```

## Configuration

Edit `render_bangla_harfbuzz.py`:

```python
# Font settings
BASE_FONT_SIZE = 60  # Base size
SS = 4               # Supersampling (4x for quality)

# Letter spacing
LETTER_SPACING_MIN = -1
LETTER_SPACING_MAX = 4

# Colors - add your own combinations
COLOR_COMBINATIONS = [
    ((0, 0, 0), (255, 255, 255), "black_white"),
    ((40, 40, 40), (250, 248, 240), "darkgray_cream"),
    # Add more...
]

# Paths
FONTS_DIR = PROJECT_DIR / "fonts_extracted"
OUT_DIR = PROJECT_DIR / "output_harfbuzz"
```

## Output Structure

```
output_harfbuzz/
├── AbuJMAkkas/
│   ├── Regular/
│   │   ├── 00000__বাংলাদেশ__abc123__ls2__black_white.png
│   │   ├── 00001__স্বাধীনতা__def456__ls1__darkgray_cream.png
│   │   └── ...
│   ├── Bold/
│   ├── Italic/
│   └── BoldItalic/
├── AdorIspat/
│   └── ...
└── ...
```

## Technical Details

### How HarfBuzz Shaping Works

```python
# 1. Create HarfBuzz font
hb_face = hb.Face(font_bytes)
hb_font = hb.Font(hb_face)

# 2. Create buffer with text
buf = hb.Buffer()
buf.add_str("স্বাধীনতা")

# 3. Set script properties (CRITICAL for Bengali)
buf.direction = "ltr"
buf.script = "Beng"  # Bengali script
buf.language = "bn"   # Bengali language

# 4. Shape! This handles all conjunct logic
hb.shape(hb_font, buf)

# 5. Get shaped glyphs with positioning
for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
    glyph_id = info.codepoint
    x_advance = pos.x_advance
    # ... use these to render
```

### Why Simple Rendering Fails

```python
# ❌ WRONG: Character-by-character
text = "ক্ষ"  # U+0995 U+09CD U+09B7
for char in text:
    draw_glyph(char)  # Draws: ক + ্ + ষ (wrong!)

# ✅ CORRECT: HarfBuzz shaping
glyphs = hb_shape(font, "ক্ষ")
for glyph in glyphs:
    draw_glyph(glyph.id)  # Draws: single ক্ষ glyph (correct!)
```

## Verification

Check if juktoborno is rendered correctly:

```bash
# Generate test images
python render_bangla_harfbuzz.py

# Look for words with conjuncts
# Example: স্বাধীনতা should show স্ব and তা as single glyphs
```

## Performance Tips

1. **Supersampling:** `SS = 4` gives best quality but slower. Try `SS = 2` for speed.
2. **Parallel Processing:** Current script is single-threaded. Can be parallelized.
3. **Font Caching:** Font loading can be cached for repeated use.

## Common Issues

### Issue 1: "No module named 'uharfbuzz'"
```bash
pip install uharfbuzz
```

### Issue 2: Conjuncts still look wrong
- Check font supports Bengali properly
- Verify `buf.script = "Beng"` is set
- Some fonts may have incomplete conjunct support

### Issue 3: Slow rendering
- Reduce `SS` (supersampling) from 4 to 2
- Reduce number of words
- Use multiprocessing (not implemented yet)

## References

- [HarfBuzz Documentation](https://harfbuzz.github.io/)
- [Bengali Script in Unicode](https://www.unicode.org/charts/PDF/U0980.pdf)
- [FreeType Documentation](https://freetype.org/freetype2/docs/documentation.html)

## Conclusion

**For proper Bangla OCR dataset generation, use `render_bangla_harfbuzz.py` with HarfBuzz.**

The simple text_renderer is great for basic use cases, but **complex scripts require proper shaping**. HarfBuzz is the industry standard for this.

---

**Need help?** Check the generated images to verify juktoborno are rendering as single glyphs, not separate characters.
