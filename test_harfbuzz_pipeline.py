"""
Test script to verify HarfBuzz rendering is being used in dataset generation.
"""

from pathlib import Path
import sys
import os

# Setup path
sys.path.insert(0, str(Path(__file__).parent))

from loguru import logger

# Set log level to DEBUG to see HarfBuzz routing
logger.remove()
logger.add(sys.stderr, level="DEBUG")

print("=" * 80)
print("TESTING HARFBUZZ PIPELINE FOR DATASET GENERATION")
print("=" * 80)

# Import after logger setup
from text_renderer.config import get_cfg
from text_renderer.render import Render

print("\n[1/4] Loading configuration from example_data/example.py...")
try:
    cfg_list = get_cfg("example_data/example.py")
    print(f"   OK - Loaded {len(cfg_list)} configurations")
    
    for i, gen_cfg in enumerate(cfg_list):
        print(f"\n   Config {i+1}: {gen_cfg.save_dir.name}")
        render_cfg = gen_cfg.render_cfg
        corpus = render_cfg.corpus if not isinstance(render_cfg.corpus, list) else render_cfg.corpus[0]
        
        print(f"      - use_harfbuzz: {corpus.cfg.use_harfbuzz}")
        print(f"      - script: {corpus.cfg.script}")
        print(f"      - language: {corpus.cfg.language}")
        
except Exception as e:
    print(f"   ERROR - Failed to load config: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n[2/4] Testing Render pipeline with corpus.sample()...")
try:
    gen_cfg = cfg_list[0]  # Use first config (bng_data)
    render = Render(gen_cfg.render_cfg)
    
    # Sample a font_text object
    font_text = render.corpus.sample()
    
    print(f"   OK - Sampled FontText:")
    print(f"      - text: '{font_text.text}'")
    print(f"      - use_harfbuzz: {font_text.use_harfbuzz}")
    print(f"      - script: {font_text.script}")
    print(f"      - language: {font_text.language}")
    
except Exception as e:
    print(f"   ERROR - Failed to sample font_text: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n[3/4] Testing draw_text_on_bg routing...")
try:
    from text_renderer.utils.draw_utils import draw_text_on_bg
    
    text_color = (0, 0, 0, 255)
    char_spacing = render.corpus.cfg.char_spacing
    
    print(f"   Rendering with:")
    print(f"      - char_spacing: {char_spacing}")
    print(f"      - use_harfbuzz: {font_text.use_harfbuzz}")
    
    # This should trigger HarfBuzz rendering with debug logging
    text_mask = draw_text_on_bg(font_text, text_color, char_spacing=char_spacing)
    
    print(f"   OK - Rendered text mask: {text_mask.size[0]}x{text_mask.size[1]} px")
    
except Exception as e:
    print(f"   ERROR - Failed to draw text: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n[4/4] Testing full rendering pipeline...")
try:
    # Generate one image
    img, text, bg, mask = render.gen_single_corpus()
    
    print(f"   OK - Generated image:")
    print(f"      - text: '{text}'")
    print(f"      - img size: {img.size}")
    print(f"      - mask size: {mask.size}")
    
except Exception as e:
    print(f"   ERROR - Failed to render: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 80)
print("SUCCESS - HARFBUZZ PIPELINE TEST COMPLETE")
print("=" * 80)
print("\nIf you see 'Using HarfBuzz rendering' messages above, HarfBuzz is working!")
print("\nTo regenerate full dataset:")
print("  python main.py --config example_data/example.py --dataset img --num_processes 1")

