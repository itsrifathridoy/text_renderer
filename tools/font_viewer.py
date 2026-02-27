import sys
from pathlib import Path

# Add parent directory to Python path to import text_renderer
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st
import typer

from text_renderer.font_manager import FontManager
from text_renderer.utils import FontText
from text_renderer.utils.draw_utils import draw_text_on_bg
from text_renderer.utils.harfbuzz_utils import (
    is_harfbuzz_available,
    detect_script,
    draw_text_on_bg_harfbuzz,
)


def main(name: str, font_dir: str):
    font_manager = FontManager(Path(font_dir), None, (10, 20))

    # Sidebar controls
    st.sidebar.title("⚙️ Rendering Options")
    font_size = st.sidebar.number_input("Font Size", min_value=30, value=48)
    text = st.sidebar.text_input("Input Text", "স্বাধীনতা")
    
    # Detect script from input text
    detected_script = detect_script(text)
    
    # Rendering mode
    rendering_modes = ["Auto", "PIL", "HarfBuzz"]
    default_mode = "HarfBuzz" if (detected_script and is_harfbuzz_available()) else "PIL"
    rendering_mode = st.sidebar.radio(
        "Rendering Mode (Auto uses HarfBuzz for complex scripts)",
        rendering_modes,
        index=rendering_modes.index(default_mode)
    )
    
    # Color controls
    text_color_r = st.sidebar.slider("Red", 0, 255, 0)
    text_color_g = st.sidebar.slider("Green", 0, 255, 0)
    text_color_b = st.sidebar.slider("Blue", 0, 255, 0)
    text_color = (text_color_r, text_color_g, text_color_b, 255)
    
    # Font filter
    st.sidebar.markdown("---")
    font_filter = st.sidebar.text_input("Filter fonts (optional)", "")
    
    # Display info
    st.sidebar.markdown("---")
    st.sidebar.info(
        f"📝 Input: **{text}**\n\n"
        f"🔤 Script: **{detected_script or 'Unknown'}**\n\n"
        f"🎨 Mode: **{rendering_mode}**\n\n"
        f"💾 Total Fonts: **{len(font_manager.font_paths)}**"
    )

    # Determine which rendering method to use
    use_harfbuzz = False
    if rendering_mode == "HarfBuzz":
        use_harfbuzz = is_harfbuzz_available()
        if not is_harfbuzz_available():
            st.warning("⚠️ HarfBuzz not available. Install: `pip install freetype-py uharfbuzz`")
    elif rendering_mode == "Auto":
        use_harfbuzz = detected_script is not None and is_harfbuzz_available()

    # Main content
    st.title("🎨 Font Viewer with Complex Script Support")
    
    col1, col2 = st.columns([1, 4])
    with col1:
        num_fonts_display = st.number_input(
            "Fonts to display",
            min_value=1,
            max_value=len(font_manager.font_paths),
            value=min(10, len(font_manager.font_paths))
        )
    
    # Filter and render fonts
    filtered_fonts = [
        fp for fp in font_manager.font_paths
        if not font_filter or font_filter.lower() in Path(fp).stem.lower()
    ]
    
    if not filtered_fonts:
        st.error(f"❌ No fonts found matching '{font_filter}'")
        return

    st.info(f"📊 Displaying {min(num_fonts_display, len(filtered_fonts))} of {len(filtered_fonts)} fonts")
    
    # Create columns for better layout
    cols = st.columns(2)
    col_idx = 0

    for i, font_path in enumerate(filtered_fonts[:num_fonts_display]):
        with cols[col_idx % 2]:
            try:
                if use_harfbuzz:
                    # Use HarfBuzz rendering for complex scripts
                    text_mask = draw_text_on_bg_harfbuzz(
                        font_path=font_path,
                        text=text,
                        font_size=font_size,
                        text_color=text_color,
                        script=detected_script,
                        language="bn" if detected_script == "Beng" else "hi" if detected_script == "Deva" else None,
                        padding_px=10
                    )
                else:
                    # Use PIL rendering
                    font = font_manager._get_font(font_path, font_size)
                    font_text = FontText(font, text, font_path)
                    text_mask = draw_text_on_bg(font_text, text_color)

                # Display
                st.markdown(f"**{Path(font_path).stem}**")
                st.image(text_mask)
                st.caption(f"Size: {text_mask.size[0]}×{text_mask.size[1]} px")
                
            except Exception as e:
                st.error(f"❌ Error rendering {Path(font_path).name}: {str(e)[:100]}")
        
        col_idx += 1


if __name__ == "__main__":
    try:
        typer.run(main)
    except SystemExit as se:
        if se.code != 0:
            raise
