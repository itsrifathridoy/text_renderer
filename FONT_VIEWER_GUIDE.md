# Font Viewer with HarfBuzz Support

The `font_viewer.py` is a Streamlit-based web application for previewing fonts with proper support for complex scripts like Bengali, Devanagari, Tamil, and others.

## Key Features

### ✨ Rendering Modes
- **Auto**: Automatically uses HarfBuzz for complex scripts, PIL for simple text
- **PIL**: Fast but limited to simple scripts (no conjunct support)
- **HarfBuzz**: Proper handling of complex scripts with conjuncts and ligatures

### 📝 Input Controls
- **Input Text**: Enter Bengali, Devanagari, Tamil, or any supported script
- **Font Size**: Adjust rendering size (30-256 px)
- **Color Controls**: RGB sliders to customize text color
- **Font Filter**: Search for specific fonts by name

### 🔤 Script Detection
Automatically detects the script of input text and recommends HarfBuzz rendering when available.

Supported scripts:
- Bengali (বাংলা) - `Beng`
- Devanagari (देवनागरी) - `Deva`
- Tamil (தமிழ்) - `Taml`
- Telugu (తెలుగు) - `Telu`
- Kannada (ಕನ್ನಡ) - `Knda`
- Malayalam (മലയാളം) - `Mlym`
- Arabic (العربية) - `Arab`
- Sinhala (සිංහල) - `Sinh`
- Thai (ไทย) - `Thai`
- Myanmar (မြန်မာ) - `Mymr`

## Installation

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

This includes:
- `streamlit` - Web UI framework
- `freetype-py` - Font rendering (HarfBuzz backend)
- `uharfbuzz` - Text shaping engine

### 2. Run the Application
```bash
streamlit run tools/font_viewer.py -- web <font_directory>
```

**Example with Bengali fonts:**
```bash
streamlit run tools/font_viewer.py -- web example_data/font
```

The app will open in your default browser at `http://localhost:8501`

## Usage

### Try Bengali Text
1. Set rendering mode to **Auto** or **HarfBuzz**
2. Paste Bengali text like: `স্বাধীনতা`, `বাংলা`, `ক্ষমা`
3. Adjust font size and colors
4. Scroll through fonts to see rendering in all available fonts

### Proper Rendering
With HarfBuzz mode, conjunct characters render correctly:
- ✅ `স্বাধীনতা` (swādhīnatā - independence) - single shaped glyph
- ✅ `ক্ষমা` (kṣamā - forgiveness) - properly shaped
- ✅ `জ্ঞান` (jñāna - knowledge) - complex ligature

### Legacy Rendering (PIL)
In PIL mode, complex characters break:
- ❌ `স্বাধীনতা` may appear as separated characters
- ❌ Conjuncts may not render at all

## Performance

Performance varies by rendering mode:

| Mode | Speed | Quality | Complexity |
|------|-------|---------|-----------|
| PIL | Very Fast | Low (simple scripts) | Simple |
| HarfBuzz | Fast | High (all scripts) | High |

For viewing 10 fonts with HarfBuzz:
- Rendering time: ~2-5 seconds
- Per-font: ~200-500ms

## Troubleshooting

### Text appears broken/separated
- Ensure **HarfBuzz** rendering mode is selected
- Install HarfBuzz: `pip install freetype-py uharfbuzz`
- Check that input text contains valid Unicode characters

### Font viewer won't start
```bash
# Reinstall dependencies
pip install --upgrade streamlit freetype-py uharfbuzz

# Clear Streamlit cache
streamlit cache clear

# Run again
streamlit run tools/font_viewer.py -- web example_data/font
```

### Slow rendering
- Reduce "Fonts to display" slider
- Use PIL mode temporarily (faster but limited quality)
- Check system resources

### HarfBuzz not available
```bash
pip install freetype-py uharfbuzz
```

## Architecture

```
Input Text (e.g., "স্বাধীনতা")
    ↓
Script Detection
    ↓ (if complex script)
HarfBuzz Shaping → PIL/Pillow rendering
    ↓
Styled Image Output
```

## Advanced Features

### Color Customization
Use RGB sliders to set custom text colors:
- Red/Green/Blue range: 0-255
- Applied to all rendered text

### Font Filtering
Search for fonts by name:
- Type "Alinur" to see all Alinur fonts
- Case-insensitive matching
- Shows filtered count

### Responsive Layout
- Automatically adjusts columns based on window width
- 2-column layout for large screens
- Single column on mobile

## Example Workflows

### Testing Bengali Fonts
1. Set text to: `দীর্ঘ বাক্য পরীক্ষা` (Long sentence test)
2. Increase font size to 60-80px
3. Scroll through fonts to find best rendering style

### Comparing Scripts
1. Select font
2. Switch between inputs:
   - Bengali: `স্বাধীনতা`
   - Devanagari: `स्वतंत्रता`
   - Tamil: `சுயாதீனம்`
3. Observe script-specific rendering differences

### Finding Suitable Fonts
1. Use font filter for specific families
2. Adjust font size to view at different scales
3. Check color combinations for contrast/readability

## Integration with Text Renderer

The font viewer uses the same rendering pipeline as the main text_renderer:
- Same HarfBuzz shaping parameters
- Consistent output with generated datasets
- Script detection from `harfbuzz_utils.py`

## Development

### Adding New Features
- Modify `tools/font_viewer.py` main() function
- Add streamlit widgets in sidebar
- Use HarfBuzz utilities from `text_renderer.utils.harfbuzz_utils`

### Testing
```bash
python test_font_viewer.py
```

## References

- [Streamlit Documentation](https://docs.streamlit.io/)
- [HarfBuzz](https://harfbuzz.github.io/)
- [FreeType](https://freetype.org/)
- [OpenType Script Tags](https://docs.microsoft.com/en-us/typography/opentype/spec/scripttags)
