#!/usr/bin/env python3
"""
Script to copy all Unicode regular fonts from fonts_extracted folder to example_data/font folder.
"""

import os
import shutil
from pathlib import Path

def is_regular_font(filename):
    """
    Determine if a font file is a regular variant.
    Returns True if the font is a regular variant (not italic, bold, light, etc.)
    """
    filename_lower = filename.lower()
    
    # Skip non-font files
    if not (filename_lower.endswith('.ttf') or filename_lower.endswith('.otf')):
        return False
    
    # If it explicitly says "Regular", it's regular
    if 'regular' in filename_lower:
        return True
    
    # Skip if it contains any style indicators
    style_indicators = ['italic', 'bold', 'light', 'medium', 'semibold', 
                       'black', 'thin', 'heavy', 'oblique', 'condensed']
    
    if any(indicator in filename_lower for indicator in style_indicators):
        return False
    
    # If no style indicators and it's a font file, consider it regular
    return True

def copy_unicode_regular_fonts(source_dir, dest_dir):
    """
    Copy all Unicode regular fonts from source_dir to dest_dir.
    """
    source_path = Path(source_dir)
    dest_path = Path(dest_dir)
    
    # Create destination directory if it doesn't exist
    dest_path.mkdir(parents=True, exist_ok=True)
    
    copied_count = 0
    skipped_count = 0
    
    print(f"Scanning fonts in: {source_path}")
    print(f"Destination folder: {dest_path}")
    print("-" * 60)
    
    # Walk through all subdirectories in fonts_extracted
    for font_family_dir in sorted(source_path.iterdir()):
        if not font_family_dir.is_dir():
            continue
            
        # Look for Unicode subfolder
        unicode_dir = font_family_dir / "Unicode"
        
        if not unicode_dir.exists() or not unicode_dir.is_dir():
            continue
        
        # Process all font files in Unicode directory
        for font_file in unicode_dir.iterdir():
            if not font_file.is_file():
                continue
            
            if is_regular_font(font_file.name):
                dest_file = dest_path / font_file.name
                
                # Copy the file
                try:
                    shutil.copy2(font_file, dest_file)
                    print(f"✓ Copied: {font_file.name}")
                    copied_count += 1
                except Exception as e:
                    print(f"✗ Error copying {font_file.name}: {e}")
                    skipped_count += 1
            else:
                skipped_count += 1
    
    print("-" * 60)
    print(f"\nSummary:")
    print(f"  Total regular fonts copied: {copied_count}")
    print(f"  Files skipped: {skipped_count}")
    print(f"\nAll Unicode regular fonts have been copied to: {dest_path}")

if __name__ == "__main__":
    # Define source and destination directories
    script_dir = Path(__file__).parent
    fonts_extracted_dir = script_dir / "fonts_extracted"
    font_dest_dir = script_dir / "example_data" / "font"
    
    # Run the copy operation
    copy_unicode_regular_fonts(fonts_extracted_dir, font_dest_dir)
