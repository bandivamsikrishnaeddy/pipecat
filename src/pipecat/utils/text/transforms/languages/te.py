#
# Copyright (c) 2024-2026, Daily
#
# SPDX-License-Identifier: BSD 2-Clause License
#

"""Telugu, for the transforms that write words.

A number ending in a scale changes before a noun: 500 is "ఐదు వందలు" alone, but
"ఐదు వందల రూపాయలు". So does one ending in 1: "ఒకటి", but "ఒక రూపాయి".
"""

import re

from pipecat.transcriptions.language import Language
from pipecat.utils.text.transforms.languages.base import (
    Context,
    Currency,
    CurrencyName,
    Gender,
    Noun,
    PluralCategory,
    SpokenLanguage,
    TransformCategory,
)

_ONES = (
    "సున్నా", "ఒకటి", "రెండు", "మూడు", "నాలుగు", "ఐదు", "ఆరు", "ఏడు", "ఎనిమిది", "తొమ్మిది",
    "పది", "పదకొండు", "పన్నెండు", "పదమూడు", "పద్నాలుగు", "పదిహేను", "పదహారు", "పదిహేడు",
    "పద్దెనిమిది", "పంతొమ్మిది",
)  # fmt: skip
_TENS = ("", "", "ఇరవై", "ముప్పై", "నలభై", "యాభై", "అరవై", "డెబ్బై", "ఎనభై", "తొంభై")
_SCALES = (
    (10_000_000, "కోటి", "కోట్లు"),
    (100_000, "లక్ష", "లక్షలు"),
    (1_000, "వెయ్యి", "వేలు"),
    (100, "వంద", "వందలు"),
)

# How the words a number counts start: day, month, week, hour, minute, year, people,
# times, EMI, instalment, rupees, percent, thousand, lakh, crore.
_COUNTED = re.compile(r"\s+(?:రోజు|నెల|వార|గంట|నిమిష|సంవత్సర|ఏళ్|మంది|సార్|ఈఎంఐ|వాయిదా|రూపాయ|శాత|వేల|లక్ష|కోట)")
# From, until, between, within, than, above.
_POSTPOSITION = re.compile(r"\s+(?:నుంచి|నుండి|వరకు|మధ్య|లోపు|కంటే|పైన)")
# A letter or vowel sign joined to what was found, which `\w` and `\b` don't see.
_JOINED = re.compile(r"[\u0c00-\u0c7f]")
_SCALE_OR_RUPEES = re.compile(r"\s*(?:వేల|లక్ష|కోట|రూపాయ)")


def _of(plural: str) -> str:
    """The form a plural takes before another word ("వందలు", "వందల")."""
    return plural[:-1] if plural.endswith("లు") else plural


def _spell(n: int, before_noun: bool) -> str:
    for size, one, many in _SCALES:
        count, rest = divmod(n, size)
        if not count:
            continue
        if count > 1:
            scale = _of(many) if rest or before_noun else many
            words = f"{_spell(count, before_noun=True)} {scale}"
        else:
            words = "నూట" if size == 100 and rest else one
        return f"{words} {_spell(rest, before_noun)}" if rest else words
    if n >= 20:
        tens, ones = divmod(n, 10)
        return f"{_TENS[tens]} {_spell(ones, before_noun)}" if ones else _TENS[tens]
    return "ఒక్క" if n == 1 and before_noun else _ONES[n]


class Telugu(SpokenLanguage):
    """Telugu, which writes numbers, percentages and amounts of money."""

    language = Language.TE
    categories = frozenset(
        {TransformCategory.NUMBERS, TransformCategory.PERCENTAGES, TransformCategory.CURRENCY}
    )

    decimal = "."
    group = ","
    lakh_grouping = True
    point = "పాయింట్"
    minus = "మైనస్"
    to = "నుంచి"

    percent = "శాతం"

    currency_codes = {"రూ": Currency.RUPEE, "Rs": Currency.RUPEE, "INR": Currency.RUPEE}
    currency_names = {
        Currency.RUPEE: CurrencyName(Noun("రూపాయి", "రూపాయలు"), Noun("పైసా", "పైసలు")),
        Currency.DOLLAR: CurrencyName(Noun("డాలర్", "డాలర్లు"), Noun("సెంట్", "సెంట్లు")),
    }
    scale_words = {"వేల": "వేల", "లక్ష": "లక్ష", "లక్షల": "లక్షల", "కోట్ల": "కోట్ల"}
    cents_joiner = ""

    def is_sure(self, category: TransformCategory, context: Context) -> bool:
        """Whether Telugu is sure enough to say what was found.

        It isn't when a suffix is joined to it ("5%కి"), when an amount's scale or
        currency follows in a form the transform can't read ("₹5 లక్షలు"), or when a
        number may change before the word after it ("500 టికెట్లు"). A range is read
        only before a word it counts, and two numbers in a row ("2-3 రోజులు") are said
        without a word between.
        """
        if _JOINED.match(context.text_after):
            return False
        if category is TransformCategory.CURRENCY:
            return not _SCALE_OR_RUPEES.match(context.text_after)
        if category is TransformCategory.NUMBERS and context.is_range:
            low, high = (int(n) for n in re.findall(r"\d+", context.written.replace(",", "")))
            return high != low + 1 and _COUNTED.match(context.text_after) is not None
        if category is TransformCategory.NUMBERS:
            # The number of an amount or a percentage left as written is left too.
            currencies = (*self.currency_symbols, *self.currency_codes)
            if context.text_before.rstrip(" .").endswith(currencies):
                return False
            if context.text_after.lstrip().startswith("%"):
                return False
            whole = context.written.replace(self.group, "")
            has_cue = _COUNTED.match(context.text_after) or _POSTPOSITION.match(context.text_after)
            if whole.isdigit() and context.after and not has_cue:
                return self.cardinal(int(whole)) == self.count(int(whole), None, context)
        return True

    def cardinal(self, n: int) -> str:
        """Spell a whole number ("ఐదు వందలు")."""
        return _spell(n, before_noun=False)

    def count(self, n: int, gender: Gender | None, context: Context) -> str:
        """Spell a whole number before a noun ("ఐదు వందల", "ఒక")."""
        return "ఒక" if n == 1 else _spell(n, before_noun=True)

    def noun_form(self, noun: Noun, category: PluralCategory, context: Context) -> str:
        """The form of a currency ("₹500 వరకు" is "ఐదు వందల రూపాయల వరకు").

        A scale in the form it takes before a noun shows one follows ("₹5 లక్షల లోన్").
        """
        form = noun.form(category)
        before_noun = context.after and context.written.endswith(("వేల", "లక్షల", "కోట్ల"))
        return _of(form) if before_noun or _POSTPOSITION.match(context.text_after) else form

    def say_number(self, whole: int, fraction: str, context: Context) -> str:
        """Say a plain number, in the form it takes before a word it counts."""
        if not fraction and _COUNTED.match(context.text_after):
            return self.count(whole, None, context)
        words = self.spell_decimal(whole, fraction)
        return _of(words) if _POSTPOSITION.match(context.text_after) else words

    def say_percent(self, whole: int, fraction: str, context: Context) -> str:
        """Say a percentage ("ఒక శాతం", "రెండు పాయింట్ ఐదు శాతం")."""
        if fraction:
            return super().say_percent(whole, fraction, context)
        return f"{self.count(whole, None, context)} {self.percent}"

    def say_amount(
        self, whole: int, fraction: str, currency: CurrencyName, context: Context
    ) -> str:
        """Say an amount ("నలభై రెండు రూపాయల యాభై పైసలు")."""
        said = super().say_amount(whole, fraction, currency, context)
        # Before the subunit, the plural currency changes as a number does.
        plural = currency.unit.other
        return said.replace(f"{plural} ", f"{_of(plural)} ")
