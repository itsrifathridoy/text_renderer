# HarfBuzz Support for Complex Scripts

## Overview

The text_renderer now supports HarfBuzz-based text shaping for complex scripts like Bengali, Devanagari, Arabic, and others that require proper handling of conjunct characters and ligatures.

## Why HarfBuzz?

PIL's simple text rendering draws characters one by one, which doesn't work correctly for complex scripts:

- **Bengali (বাংলা)**: Conjunct characters (যুক্তাক্ষর/juktoborno) like `ক্ষ`, `স্ব`, `জ্ঞ` are rendered as separate characters instead of single glyphs
- **Devanagari (देवनागरी)**: Complex ligatures and matras are not positioned correctly
- **Arabic (العربية)**: Character joining and contextual forms are not applied

HarfBuzz is an industry-standard text shaping engine that properly handles these complexities.

## Installation

Install the required dependencies:

```bash
pip install freetype-py uharfbuzz
```

Or update from requirements.txt:

```bash
pip install -r requirements.txt
```

## Usage

### Enable HarfBuzz in Your Configuration

Update your corpus configuration to enable HarfBuzz:

```python
from text_renderer.corpus import *

corpus_cfg = CharCorpusCfg(
    text_paths=[TEXT_DIR / "bng_text.txt"],
    chars_file=CHAR_DIR / "bng.txt",
    font_dir=FONT_DIR,
    font_size=(30, 50),
    use_harfbuzz=True,  # Enable HarfBuzz rendering
    script="Beng",      # Script tag (auto-detected if None)
    language="bn",      # Language tag (optional)
)
```

### Supported Script Tags

Common script tags for HarfBuzz:

- `"Beng"` - Bengali (বাংলা)
- `"Deva"` - Devanagari (देवनागरी)
- `"Arab"` - Arabic (العربية)
- `"Taml"` - Tamil (தமிழ்)
- `"Telu"` - Telugu (తెలుగు)
- `"Knda"` - Kannada (ಕನ್ನಡ)
- `"Mlym"` - Malayalam (മലയാളം)
- `"Guru"` - Gurmukhi (ਗੁਰਮੁਖੀ)
- `"Gujr"` - Gujarati (ગુજરાતી)
- `"Orya"` - Oriya (ଓଡ଼ିଆ)
- `"Sinh"` - Sinhala (සිංහල)
- `"Thai"` - Thai (ไทย)
- `"Mymr"` - Myanmar (မြန်မာ)

### Auto-Detection

If you don't specify a script tag, it will be auto-detected from the text:

```python
corpus_cfg = CharCorpusCfg(
    text_paths=[TEXT_DIR / "bng_text.txt"],
    chars_file=CHAR_DIR / "bng.txt",
    font_dir=FONT_DIR,
    font_size=(30, 50),
    use_harfbuzz=True,  # Script will be auto-detected
)
```

## Example: Bengali Dataset

The `example_data/example.py` is already configured for Bengali with HarfBuzz:

```python
font_cfg = dict(
    font_dir=FONT_DIR,
    font_list_file=FONT_LIST_DIR / "font_list.txt",
    font_size=(30, 31),
    use_harfbuzz=True,  # Enabled for Bengali
    script="Beng",
    language="bn",
)
```

Run the example:

```bash
python main.py --config example_data/example.py --dataset bng_data
```

## Comparison: PIL vs HarfBuzz

### PIL Rendering (Old - Incorrect)
```
ক + ্ + ষ = ক্ষ (rendered as 3 separate glyphs)
```

### HarfBuzz Rendering (New - Correct)
```
ক + ্ + ষ = ক্ষ (rendered as 1 properly shaped glyph)
```

## Configuration Parameters

### CorpusCfg Parameters

- `use_harfbuzz` (bool): Enable HarfBuzz rendering (default: False)
- `script` (Optional[str]): Script tag for HarfBuzz (default: auto-detect)
- `language` (Optional[str]): Language tag for HarfBuzz (default: based on script)

### Rendering Options

HarfBuzz rendering includes:
- **Supersampling**: 4x rendering for better quality
- **Letter spacing**: Controlled spacing between characters
- **Padding**: Automatic padding around text
- **Anti-aliasing**: LANCZOS downsampling for smooth edges

## Fallback Behavior

If HarfBuzz is not available or fails:
1. Logs a warning message
2. Falls back to PIL rendering automatically
3. No errors thrown, but complex scripts may not render correctly

## Performance

HarfBuzz rendering is slightly slower than PIL due to:
- Text shaping computation
- 4x supersampling
- Glyph-by-glyph rendering with FreeType

For large datasets, expect ~20-30% longer generation time, but with much better quality for complex scripts.

## Troubleshooting

### ImportError: No module named 'freetype'

Install dependencies:
```bash
pip install freetype-py uharfbuzz
```

### HarfBuzz rendering looks wrong

1. Check if font supports your script
2. Verify script tag is correct
3. Try different fonts designed for your script

### Text appears blank

1. Font may not have glyphs for characters
2. Check char_spacing and padding_px values
3. Verify font file is not corrupted

## Technical Details

### Architecture

```
Text Input
    ↓
HarfBuzz Shaping (script-aware)
    ↓
Glyph IDs + Positions
    ↓
FreeType Rendering (glyph-by-glyph)
    ↓
PIL Image Composition
    ↓
Text Mask Output
```

### Key Components

1. **harfbuzz_utils.py**: HarfBuzz integration
   - `hb_shape()`: Text shaping with script/language
   - `render_text_mask_harfbuzz()`: Full rendering pipeline
   - `detect_script()`: Auto-detect script from Unicode ranges

2. **draw_utils.py**: Updated to support HarfBuzz
   - Checks `font_text.use_harfbuzz` flag
   - Falls back to PIL if HarfBuzz unavailable

3. **corpus.py**: Configuration support
   - New parameters: `use_harfbuzz`, `script`, `language`
   - Passes to FontText objects

## References

- [HarfBuzz Documentation](https://harfbuzz.github.io/)
- [FreeType Documentation](https://freetype.org/freetype2/docs/)
- [OpenType Script Tags](https://docs.microsoft.com/en-us/typography/opentype/spec/scripttags)
- [Unicode Script Property](https://www.unicode.org/reports/tr24/)
