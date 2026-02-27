"""
Quick test to verify HarfBuzz properly renders Bengali conjuncts (juktoborno).

This script renders a few test words and saves them to demonstrate proper shaping.
"""

from pathlib import Path
from render_bangla_harfbuzz import (
    list_font_files,
    font_supports_bengali,
    render_mask_fitted,
    compose_text_on_bg
)

PROJECT_DIR = Path(__file__).parent
FONTS_DIR = PROJECT_DIR / "fonts_extracted"
TEST_OUTPUT = PROJECT_DIR / "test_juktoborno"

# Test words with various conjuncts
TEST_WORDS = [
    ("বাংলাদেশ", "Bangladesh - contains ং"),
    ("স্বাধীনতা", "Independence - স্ব (s+wa)"),
    ("ক্ষেত্র", "Field - ক্ষ (k+sh), ত্র (t+ra)"),
    ("প্রকৃতি", "Nature - প্র (p+ra), কৃ (k+ri)"),
    ("চূড়ান্ত", "Final - ড়, ন্ত (n+ta)"),
    ("রক্তক্ষয়ী", "Bloody - ক্ত, ক্ষ, য়"),
    ("গ্রন্থাগার", "Library - গ্র (g+ra), ন্থ (n+tha)"),
    ("দ্রুত", "Fast - দ্র (d+ra)"),
    ("জ্ঞান", "Knowledge - জ্ঞ (g+ya)"),
    ("স্ত্রী", "Woman - স্ত্র (s+t+ri)"),
]


def main():
    TEST_OUTPUT.mkdir(exist_ok=True)
    
    print("=" * 70)
    print("Testing Bengali Juktoborno Rendering with HarfBuzz")
    print("=" * 70)
    
    # Get first Bengali-supporting font
    font_files = list_font_files(FONTS_DIR)
    test_font = None
    
    for font_path in font_files:
        if font_supports_bengali(font_path):
            test_font = font_path
            break
    
    if not test_font:
        print("❌ No Bengali-supporting font found!")
        return
    
    print(f"\n✅ Using font: {test_font.name}")
    print(f"📁 Output directory: {TEST_OUTPUT.resolve()}\n")
    
    for i, (word, description) in enumerate(TEST_WORDS):
        try:
            print(f"{i+1}. Rendering: {word}")
            print(f"   {description}")
            
            # Render with HarfBuzz shaping
            mask = render_mask_fitted(test_font, word, font_px=80, letter_spacing=2)
            
            # Create image with white text on black background for visibility
            img = compose_text_on_bg(mask, (255, 255, 255), (0, 0, 0))
            
            # Save
            filename = f"{i+1:02d}_{word}.png"
            img.save(TEST_OUTPUT / filename)
            print(f"   ✓ Saved: {filename}\n")
            
        except Exception as e:
            print(f"   ✗ Failed: {e}\n")
    
    print("=" * 70)
    print("✅ Test complete!")
    print(f"\nCheck the images in: {TEST_OUTPUT.resolve()}")
    print("\nIf juktoborno are rendered correctly, you should see:")
    print("  - ক্ষ as a single combined glyph (not ক + ্ + ষ)")
    print("  - স্ব as a single combined glyph (not স + ্ + ব)")
    print("  - etc.")
    print("=" * 70)


if __name__ == "__main__":
    main()
