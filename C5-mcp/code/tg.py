"""tg.py: a tiny reader for Praat TextGrid files (long text format), standard library only.

    from tg import read_tier
    words = read_tier("stimuli/audio01.TextGrid", "words")   # [(start_s, end_s, label), ...]

Pause labels such as "sp", "sil" and "" are returned like any other label; filter them yourself.
"""
import re


def tiers(path):
    text = open(path, encoding="utf-8").read()
    return re.findall(r'name = "(.*)"', text)


def read_tier(path, tier):
    text = open(path, encoding="utf-8").read()
    for block in re.split(r"\n\s*item \[\d+\]:", text)[1:]:
        if re.search(r'name = "(.*)"', block).group(1) == tier:
            return [(float(a), float(b), t) for a, b, t in
                    re.findall(r'xmin = ([\d.]+)\s*\n\s*xmax = ([\d.]+)\s*\n\s*text = "(.*)"', block)]
    raise KeyError(f"no tier {tier!r}; tiers are {tiers(path)}")
