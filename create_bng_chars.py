#!/usr/bin/env python3
"""Create Bangla character file with proper UTF-8 encoding."""

import os
from pathlib import Path

# Basic Bangla characters
chars = [
    ' ',  # space
    # Vowels (স্বরবর্ণ)
    'অ', 'আ', 'ই', 'ঈ', 'উ', 'ঊ', 'ঋ', 'এ', 'ঐ', 'ও', 'ঔ',
    # Consonants (ব্যঞ্জনবর্ণ)
    'ক', 'খ', 'গ', 'ঘ', 'ঙ',
    'চ', 'ছ', 'জ', 'ঝ', 'ঞ',
    'ট', 'ঠ', 'ড', 'ঢ', 'ণ',
    'ত', 'থ', 'দ', 'ধ', 'ন',
    'প', 'ফ', 'ব', 'ভ', 'ম',
    'য', 'র', 'ল',
    'শ', 'ষ', 'স', 'হ',
    '\u09dc',  # ড় (precomposed RRA)
    '\u09dd',  # ঢ় (precomposed RHA)
    '\u09df',  # য় (precomposed YYA)
    # Vowel diacritics (কার)
    'া', 'ি', 'ী', 'ু', 'ূ', 'ৃ', 'ে', 'ৈ', 'ো', 'ৌ',
    # Special marks
    'ং', 'ঃ', 'ঁ', '্', 'ৎ', 'ঽ',
    # Numbers
    '০', '১', '২', '৩', '৪', '৫', '৬', '৭', '৮', '৯',
    # Punctuation
    '।', '॥',
    # Additional characters
    'ঀ', '঄', 'ঌ', 'ৄ', 'ৗ', 'ৠ', 'ৡ', 'ৢ', 'ৣ',
]

output_file = Path(__file__).parent / "example_data" / "char" / "bng.txt"

with open(output_file, 'w', encoding='utf-8') as f:
    for char in chars:
        f.write(char + '\n')

print(f"Created {output_file} with {len(chars)} characters")
