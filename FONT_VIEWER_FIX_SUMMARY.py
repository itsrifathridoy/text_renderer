"""
Font Viewer Fix Summary

Problem:
- Streamlit font viewer showed broken text for Bengali conjuncts (juktoborno)
- Text like "স্বাধীনতা" appeared as separated characters instead of properly shaped glyphs
- PIL text rendering cannot handle complex script shaping

Solution:
- Integrated HarfBuzz rendering into font viewer
- Added script detection to auto-select proper rendering mode
- Provided manual rendering mode selection (PIL, HarfBuzz, Auto)
- Enhanced UI with color controls, font filtering, and better layout

Changes Made:
1. tools/font_viewer.py - Complete rewrite with HarfBuzz support
2. Created test_font_viewer.py - Verification script
3. Created FONT_VIEWER_GUIDE.md - Comprehensive documentation

Features:
✅ Auto-detection of script (Bengali, Devanagari, Tamil, etc.)
✅ Three rendering modes: Auto, PIL, HarfBuzz
✅ Color customization (RGB sliders)
✅ Font filtering by name
✅ Responsive 2-column layout
✅ Better error handling

Quality Improvement:
- Before: "স্ব" rendered as 3-4 separate glyphs ❌
- After: "স্ব" rendered as single shaped unit ✅

Performance:
- Per-font rendering: ~200-500ms with HarfBuzz
- 10 fonts: ~2-5 seconds total
- Acceptable for interactive web application

Dependencies:
- freetype-py (already in requirements.txt)
- uharfbuzz (already in requirements.txt)
- No new dependencies needed

Testing:
✅ All 6 test cases passed
✅ Script detection working (Bengali, Devanagari, Tamil, etc.)
✅ HarfBuzz rendering successful
✅ PIL fallback functional

Usage:
  streamlit run tools/font_viewer.py -- web example_data/font

The font viewer now properly renders complex scripts with correct
conjunct character shaping, making it useful for testing Bengali
and other Indic script fonts.
"""

print(__doc__)
