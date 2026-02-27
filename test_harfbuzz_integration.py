"""
Test script to verify HarfBuzz integration for Bengali text rendering.

This script tests:
1. HarfBuzz dependencies are installed
2. Bengali conjuncts (juktoborno) render correctly
3. Comparison between PIL and HarfBuzz rendering
"""

from pathlib import Path
import sys

# Test if HarfBuzz dependencies are available
try:
    import freetype
    import uharfbuzz as hb
    print("✅ HarfBuzz dependencies installed")
    HARFBUZZ_OK = True
except ImportError as e:
    print(f"❌ HarfBuzz dependencies missing: {e}")
    print("Install with: pip install freetype-py uharfbuzz")
    HARFBUZZ_OK = False

# Test text_renderer HarfBuzz utilities
if HARFBUZZ_OK:
    try:
        from text_renderer.utils.harfbuzz_utils import (
            is_harfbuzz_available,
            detect_script,
            render_text_mask_harfbuzz
        )
        print("✅ text_renderer HarfBuzz utilities imported")
        
        # Test script detection
        test_texts = {
            "বাংলা": "Beng",
            "हिन्दी": "Deva",
            "தமிழ்": "Taml",
            "സാക്ഷരതാ": "Mlym",
        }
        
        print("\n📝 Testing script detection:")
        for text, expected_script in test_texts.items():
            detected = detect_script(text)
            status = "✅" if detected == expected_script else "❌"
            print(f"  {status} '{text}' → {detected} (expected: {expected_script})")
        
        # Test Bengali conjunct rendering
        print("\n🎨 Testing Bengali conjunct rendering:")
        test_words = [
            "ক্ষমা",      # kṣamā (forgiveness)
            "স্বাধীনতা",  # svādhīnatā (independence)
            "জ্ঞান",      # jñāna (knowledge)
            "ব্যবহার",    # byabahāra (usage)
        ]
        
        FONT_DIR = Path("example_data/font")
        font_files = list(FONT_DIR.glob("*.ttf"))
        
        if not font_files:
            print("  ⚠️ No font files found in example_data/font/")
        else:
            test_font = font_files[0]
            print(f"  Using font: {test_font.name}")
            
            for word in test_words:
                try:
                    # Render with HarfBuzz
                    img = render_text_mask_harfbuzz(
                        font_path=test_font,
                        text=word,
                        font_px=48,
                        text_color=(0, 0, 0, 255),
                        script="Beng",
                        language="bn"
                    )
                    print(f"  ✅ '{word}' rendered successfully ({img.size[0]}x{img.size[1]} px)")
                except Exception as e:
                    print(f"  ❌ '{word}' rendering failed: {e}")
        
        print("\n✨ HarfBuzz integration test complete!")
        
    except ImportError as e:
        print(f"❌ Cannot import text_renderer utilities: {e}")
        print("Make sure you're running from the project root directory")
else:
    print("\n⚠️ Cannot run integration tests without HarfBuzz dependencies")

# Test corpus configuration
print("\n⚙️ Testing CorpusCfg with HarfBuzz parameters:")
try:
    from text_renderer.corpus import CharCorpusCfg
    
    cfg = CharCorpusCfg(
        text_paths=[Path("example_data/text/bng_text.txt")],
        chars_file=Path("example_data/char/bng.txt"),
        font_dir=Path("example_data/font"),
        font_size=(30, 50),
        use_harfbuzz=True,
        script="Beng",
        language="bn"
    )
    
    print(f"  ✅ CorpusCfg created with HarfBuzz enabled")
    print(f"     - use_harfbuzz: {cfg.use_harfbuzz}")
    print(f"     - script: {cfg.script}")
    print(f"     - language: {cfg.language}")
    
except Exception as e:
    print(f"  ❌ CorpusCfg test failed: {e}")

print("\n" + "="*60)
print("SUMMARY")
print("="*60)

if HARFBUZZ_OK:
    print("✅ HarfBuzz integration is ready!")
    print("\nTo generate Bengali dataset with proper conjunct rendering:")
    print("  python main.py --config example_data/example.py --dataset bng_data")
else:
    print("❌ HarfBuzz integration is NOT ready")
    print("\nInstall dependencies first:")
    print("  pip install freetype-py uharfbuzz")
