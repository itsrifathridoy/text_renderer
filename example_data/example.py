import inspect
import os
from pathlib import Path

from text_renderer.config import (
    FixedTextColorCfg,
    GeneratorCfg,
    NormPerspectiveTransformCfg,
    RangeTextColorCfg,
    RenderCfg,
)
from text_renderer.corpus import *
from text_renderer.effect import *

CURRENT_DIR = Path(os.path.abspath(os.path.dirname(__file__)))
OUT_DIR = CURRENT_DIR / "output"
DATA_DIR = CURRENT_DIR
BG_DIR = DATA_DIR / "bg"
CHAR_DIR = DATA_DIR / "char"
FONT_DIR = DATA_DIR / "font"
FONT_LIST_DIR = DATA_DIR / "font_list"
TEXT_DIR = DATA_DIR / "text"

font_cfg = dict(
    font_dir=FONT_DIR,
    font_list_file=FONT_LIST_DIR / "font_list.txt",
    font_size=(30, 31),
    use_harfbuzz=True,  # Enable HarfBuzz for proper Bengali rendering
    script="Beng",      # Bengali script
    language="bn",      # Bengali language
)

perspective_transform = NormPerspectiveTransformCfg(20, 20, 1.5)


def get_bng_char_corpus():
    return CharCorpus(
        CharCorpusCfg(
            text_paths=[TEXT_DIR / "bng_text_hf.txt"],
            filter_by_chars=True,
            chars_file=CHAR_DIR / "bng.txt",
            length=(5, 10),
            char_spacing=(-0.3, 1.3),
            **font_cfg
        ),
    )


def base_cfg(
    name: str, corpus, corpus_effects=None, layout_effects=None, layout=None, gray=True
):
    return GeneratorCfg(
        num_image=50,
        save_dir=OUT_DIR / name,
        render_cfg=RenderCfg(
            bg_dir=BG_DIR,
            perspective_transform=perspective_transform,
            gray=gray,
            layout_effects=layout_effects,
            layout=layout,
            corpus=corpus,
            corpus_effects=corpus_effects,
        ),
    )


def bng_data():
    return base_cfg(
        inspect.currentframe().f_code.co_name,
        corpus=get_bng_char_corpus(),
        corpus_effects=Effects(
            [
                Line(0.5, color_cfg=FixedTextColorCfg()),
                OneOf([DropoutRand(), DropoutVertical()]),
            ]
        ),
    )


def bng_word_data():
    return base_cfg(
        inspect.currentframe().f_code.co_name,
        corpus=WordCorpus(
            WordCorpusCfg(
                text_paths=[TEXT_DIR / "bng_text_hf.txt"],
                filter_by_chars=True,
                chars_file=CHAR_DIR / "bng.txt",
                **font_cfg
            ),
        ),
    )


def bng_enum_data():
    return base_cfg(
        inspect.currentframe().f_code.co_name,
        corpus=EnumCorpus(
            EnumCorpusCfg(
                text_paths=[TEXT_DIR / "bng_text_hf.txt"],
                filter_by_chars=True,
                chars_file=CHAR_DIR / "bng.txt",
                **font_cfg
            ),
        ),
    )


def bng_rand_data():
    return base_cfg(
        inspect.currentframe().f_code.co_name,
        corpus=RandCorpus(
            RandCorpusCfg(chars_file=CHAR_DIR / "bng.txt", **font_cfg),
        ),
    )


# fmt: off
# The configuration file must have a configs variable
configs = [
    bng_data(),
    bng_word_data(),
    bng_enum_data(),
    bng_rand_data(),
]
# fmt: on
