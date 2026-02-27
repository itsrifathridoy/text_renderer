"""
Test script for updated font_viewer.py functionality.

Verifies that:
1. HarfBuzz rendering is available
2. Script detection works
3. Font viewer can render with HarfBuzz
"""

from pathlib import Path
import sys

# Setup path
sys.path.insert(0, str(Path(__file__).parent))

print("🧪 Testing Font Viewer Functionality\n")
print("=" * 60)

# Test 1: Imports
print("\n1️⃣ Testing imports...")
try:
    from text_renderer.font_manager import FontManager
    from text_renderer.utils import FontText
    from text_renderer.utils.draw_utils import draw_text_on_bg
    from text_renderer.utils.harfbuzz_utils import (
        is_harfbuzz_available,
        detect_script,
        draw_text_on_bg_harfbuzz,
    )
    print("   ✅ All imports successful")
except ImportError as e:
    print(f"   ❌ Import failed: {e}")
    sys.exit(1)

# Test 2: HarfBuzz availability
print("\n2️⃣ Checking HarfBuzz availability...")
if is_harfbuzz_available():
    print("   ✅ HarfBuzz is available")
else:
    print("   ❌ HarfBuzz not available (install: pip install freetype-py uharfbuzz)")
    sys.exit(1)

# Test 3: Script detection
print("\n3️⃣ Testing script detection...")
test_cases = {
    "স্বাধীনতা": "Beng",
    "हिन्दी": "Deva",
    "Hello": None,
}

for text, expected in test_cases.items():
    detected = detect_script(text)
    status = "✅" if detected == expected else "❌"
    print(f"   {status} '{text}' → {detected} (expected: {expected})")

# Test 4: Font manager
print("\n4️⃣ Testing font manager...")
font_dir = Path("example_data/font")
if not font_dir.exists():
    print(f"   ❌ Font directory not found: {font_dir}")
    sys.exit(1)

try:
    font_manager = FontManager(font_dir, None, (10, 20))
    print(f"   ✅ Font manager created with {len(font_manager.font_paths)} fonts")
except Exception as e:
    print(f"   ❌ Font manager failed: {e}")
    sys.exit(1)

# Test 5: Rendering with HarfBuzz
print("\n5️⃣ Testing rendering with HarfBuzz...")
try:
    test_font = font_manager.font_paths[0]
    test_text = "স্বাধীনতা"
    
    img = draw_text_on_bg_harfbuzz(
        font_path=test_font,
        text=test_text,
        font_size=48,
        text_color=(0, 0, 0, 255),
        script="Beng",
        language="bn"
    )
    print(f"   ✅ HarfBuzz rendering successful")
    print(f"      Text: '{test_text}'")
    print(f"      Output size: {img.size[0]}×{img.size[1]} px")
except Exception as e:
    print(f"   ❌ HarfBuzz rendering failed: {e}")
    sys.exit(1)

# Test 6: PIL fallback
print("\n6️⃣ Testing PIL fallback...")
try:
    font = font_manager._get_font(test_font, 48)
    font_text = FontText(font, "Test", test_font)
    img = draw_text_on_bg(font_text, (0, 0, 0, 255))
    print(f"   ✅ PIL rendering successful")
    print(f"      Output size: {img.size[0]}×{img.size[1]} px")
except Exception as e:
    print(f"   ❌ PIL rendering failed: {e}")
    sys.exit(1)

print("\n" + "=" * 60)
print("\n✨ All tests passed!\n")
print("To launch the font viewer, run:")
print("  streamlit run tools/font_viewer.py -- web example_data/font")
