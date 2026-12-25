#
# Copyright (c) 2024-2026, Daily
#
# SPDX-License-Identifier: BSD 2-Clause License
#

"""Telugu: what a voice agent should say."""

import pytest

from pipecat.transcriptions.language import Language
from pipecat.utils.text.transforms.languages import Telugu
from tests.text_transform_language_helpers import (
    DEFAULT_FORMATTER,
    FULL_FORMATTER,
    TRANSFORMS,
    Gap,
    Readings,
    case_params,
    categories_with_cases,
    reading_params,
)

TE = Language.TE

CASES = {
    "expand_numbers": [
        (TE, "మొత్తం 0, 100, 101, 500", "మొత్తం సున్నా, వంద, నూట ఒకటి, ఐదు వందలు"),
        (TE, "మొత్తం 1,25,000", "మొత్తం లక్ష ఇరవై ఐదు వేలు"),
        (TE, "మొత్తం 2,50,00,000", "మొత్తం రెండు కోట్ల యాభై లక్షలు"),
        (TE, "-2.05", "మైనస్ రెండు పాయింట్ సున్నా ఐదు"),
        # The form before a word it counts, and before a postposition.
        (TE, "1 నెల, 21 రోజులు, 500 మంది", "ఒక నెల, ఇరవై ఒక్క రోజులు, ఐదు వందల మంది"),
        (TE, "500 నుంచి 1000 వరకు", "ఐదు వందల నుంచి వెయ్యి వరకు"),
        # Left where the number may change before the next word.
        (TE, "5 టికెట్లు, 500 టికెట్లు", "ఐదు టికెట్లు, 500 టికెట్లు"),
        (TE, "2019లో, కోడ్ 004512", "2019లో, కోడ్ 004512"),
    ],
    "expand_numbers(digit_cutoff=2025)": [
        (TE, "కోడ్ 4523", "కోడ్ 4 5 2 3"),
    ],
    "expand_percentages": [
        (TE, "12.5%, 21%, 100%", "పన్నెండు పాయింట్ ఐదు శాతం, ఇరవై ఒక్క శాతం, వంద శాతం"),
        (TE, "5%కి", "5%కి"),
    ],
    "expand_currency": [
        (TE, "₹1, ₹21, ₹500", "ఒక రూపాయి, ఇరవై ఒక్క రూపాయలు, ఐదు వందల రూపాయలు"),
        (TE, "₹42.50", "నలభై రెండు రూపాయల యాభై పైసలు"),
        (TE, "రూ.500, Rs 500, $25", "ఐదు వందల రూపాయలు, ఐదు వందల రూపాయలు, ఇరవై ఐదు డాలర్లు"),
        (TE, "₹100-200 మధ్య", "వంద రూపాయల నుంచి రెండు వందల రూపాయల మధ్య"),
        (TE, "₹1 లక్ష", "ఒక లక్ష రూపాయలు"),
        (TE, "₹2 కోట్ల ఇల్లు", "రెండు కోట్ల రూపాయల ఇల్లు"),
        (TE, "₹500 రూపాయలు", "ఐదు వందల రూపాయలు"),
        (TE, "₹500 రూపాయలకు, ₹500కి", "₹500 రూపాయలకు, ₹500కి"),
        (TE, "₹5 లక్షలు, ₹2 కోట్లు", "₹5 లక్షలు, ₹2 కోట్లు"),
    ],
}

# As written, by default, and with every option on.
EVERYDAY = [
    ("మీ బాకీ ₹12,500.", "మీ బాకీ పన్నెండు వేల ఐదు వందల రూపాయలు.", "మీ బాకీ పన్నెండు వేల ఐదు వందల రూపాయలు."),
    ("ఇంకా 6 నెలలు ఉన్నాయి.", "ఇంకా 6 నెలలు ఉన్నాయి.", "ఇంకా ఆరు నెలలు ఉన్నాయి."),
    ("వడ్డీ 1.5% మాత్రమే.", "వడ్డీ ఒకటి పాయింట్ ఐదు శాతం మాత్రమే.", "వడ్డీ ఒకటి పాయింట్ ఐదు శాతం మాత్రమే."),
    ("మీ రుణం ₹5 లక్షలు.", "మీ రుణం ₹5 లక్షలు.", "మీ రుణం ₹5 లక్షలు."),
]


READINGS: Readings = {
    "one before a noun": [
        (TE, "ఇంకా 1 ఈఎంఐ మాత్రమే మిగిలి ఉంది.", "ఇంకా ఒక ఈఎంఐ మాత్రమే మిగిలి ఉంది."),
        Gap(
            TE,
            "మీకు 1 మెసేజ్ ఉంది.",
            "మీకు ఒక మెసేజ్ ఉంది.",
            'A 1 may count the next word or not ("1 నొక్కండి"), so it is left',
        ),
        Gap(
            TE,
            "మీకు 1 కొత్త ఆఫర్ ఉంది.",
            "మీకు ఒక కొత్త ఆఫర్ ఉంది.",
            'A 1 may count the next word or not ("1 నొక్కండి"), so it is left',
        ),
    ],
    "number ends a sentence": [
        (
            TE,
            "మీకు మిగిలిన వాయిదాలు 3. ఈరోజు చెల్లిస్తారా?",
            "మీకు మిగిలిన వాయిదాలు మూడు. ఈరోజు చెల్లిస్తారా?",
        ),
    ],
    "opening hours": [
        (
            TE,
            "మా బ్రాంచ్ 10-5 గంటల మధ్య తెరిచి ఉంటుంది.",
            "మా బ్రాంచ్ పది నుంచి ఐదు గంటల మధ్య తెరిచి ఉంటుంది.",
        ),
        Gap(
            TE,
            "మా ఆఫీస్ టైమింగ్స్ 9-6.",
            "మా ఆఫీస్ టైమింగ్స్ తొమ్మిది నుంచి ఆరు.",
            "A range of plain numbers is read only before a counted noun",
        ),
    ],
    "counted range": [
        (
            TE,
            "మీ ఆర్డర్ 2-3 రోజుల్లో వస్తుంది.",
            "మీ ఆర్డర్ రెండు-మూడు రోజుల్లో వస్తుంది.",
        ),
        (
            TE,
            "రీఫండ్ 5-7 రోజుల్లో వస్తుంది.",
            "రీఫండ్ ఐదు నుంచి ఏడు రోజుల్లో వస్తుంది.",
        ),
    ],
    "phone number": [
        Gap(
            TE,
            "మా నంబర్ 98765 43210.",
            "మా నంబర్ తొమ్మిది ఎనిమిది ఏడు ఆరు ఐదు నాలుగు మూడు రెండు ఒకటి సున్నా.",
            "expand_numbers reads each group of digits as a quantity",
        ),
        Gap(
            TE,
            "మా నంబర్ +91 98765 43210.",
            "మా నంబర్ తొమ్మిది ఒకటి తొమ్మిది ఎనిమిది ఏడు ఆరు ఐదు నాలుగు మూడు రెండు ఒకటి సున్నా.",
            "expand_numbers reads each group of digits as a quantity",
        ),
    ],
    "day and month name": [
        Gap(
            TE,
            "మీ అపాయింట్‌మెంట్ మే 10న ఉంది.",
            "మీ అపాయింట్‌మెంట్ మే పదిన ఉంది.",
            "A suffix joined to a number has no mark, so the number is left",
        ),
        (
            TE,
            "కొత్త ప్లాన్ జూన్ 1 నుంచి మొదలవుతుంది.",
            "కొత్త ప్లాన్ జూన్ ఒకటి నుంచి మొదలవుతుంది.",
        ),
    ],
    "year": [
        Gap(
            TE,
            "మా కంపెనీ 1985లో మొదలైంది.",
            "మా కంపెనీ పంతొమ్మిది వందల ఎనభై ఐదులో మొదలైంది.",
            "A suffix joined to a number has no mark, so the number is left",
        ),
        Gap(
            TE,
            "మీరు 2019లో లోన్ తీసుకున్నారు.",
            "మీరు రెండు వేల పంతొమ్మిదిలో లోన్ తీసుకున్నారు.",
            "A suffix joined to a number has no mark, so the number is left",
        ),
    ],
    "grouped number": [
        (
            TE,
            "మీ ఖాతాలో 1,250 పాయింట్లు ఉన్నాయి.",
            "మీ ఖాతాలో వెయ్యి రెండు వందల యాభై పాయింట్లు ఉన్నాయి.",
        ),
        (
            TE,
            "మాకు 2,50,000 మంది కస్టమర్లు ఉన్నారు.",
            "మాకు రెండు లక్షల యాభై వేల మంది కస్టమర్లు ఉన్నారు.",
        ),
    ],
    "one percent": [
        (TE, "ప్రాసెసింగ్ ఫీజు 1% ఉంటుంది.", "ప్రాసెసింగ్ ఫీజు ఒక శాతం ఉంటుంది."),
        Gap(
            TE,
            "మీ వడ్డీ 1%కి తగ్గింది.",
            "మీ వడ్డీ ఒక శాతానికి తగ్గింది.",
            "A suffix joined to a number has no mark, so the number is left",
        ),
    ],
    "percent range": [
        (
            TE,
            "ఈ ఆర్డర్‌పై 10-15% తగ్గింపు ఉంది.",
            "ఈ ఆర్డర్‌పై పది నుంచి పదిహేను శాతం తగ్గింపు ఉంది.",
        ),
    ],
    "one of a currency": [
        (TE, "మీరు ₹1 చెల్లించాలి.", "మీరు ఒక రూపాయి చెల్లించాలి."),
        Gap(
            TE,
            "ఈ ఆఫర్ ₹1కే వస్తుంది.",
            "ఈ ఆఫర్ ఒక రూపాయికే వస్తుంది.",
            "A suffix joined to a number has no mark, so the number is left",
        ),
    ],
    "local currency": [
        (TE, "రూ. 5,00,000 పైన లోన్ కావాలా?", "ఐదు లక్షల రూపాయల పైన లోన్ కావాలా?"),
        (
            TE,
            "మీ వాయిదా ₹2,500 ఈరోజు చెల్లించాలి.",
            "మీ వాయిదా రెండు వేల ఐదు వందల రూపాయలు ఈరోజు చెల్లించాలి.",
        ),
        (
            TE,
            "ఈ ప్లాన్ ధర రూ. 499.",
            "ఈ ప్లాన్ ధర నాలుగు వందల తొంభై తొమ్మిది రూపాయలు.",
        ),
        (TE, "మీ బిల్లు INR 850.", "మీ బిల్లు ఎనిమిది వందల యాభై రూపాయలు."),
    ],
    "large amount": [
        (
            TE,
            "మీకు ₹5 లక్షల లోన్ మంజూరైంది.",
            "మీకు ఐదు లక్షల రూపాయల లోన్ మంజూరైంది.",
        ),
        Gap(
            TE,
            "మీ లోన్ మొత్తం ₹2.5 లక్షలు.",
            "మీ లోన్ మొత్తం రెండున్నర లక్షల రూపాయలు.",
            "The transform doesn't see a scale that ends in a vowel sign",
        ),
        Gap(
            TE,
            "మీరు ₹10L వరకు లోన్ తీసుకోవచ్చు.",
            "మీరు పది లక్షల రూపాయల వరకు లోన్ తీసుకోవచ్చు.",
            "Telugu doesn't read scale abbreviations",
        ),
    ],
    "one of a unit": "Telugu doesn't write units.",
    "decimal unit": "Telugu doesn't write units.",
    "unit range": "Telugu doesn't write units.",
    "date in a sentence": "Telugu doesn't write numeric dates.",
    "date without a year": "Telugu doesn't write numeric dates.",
    "time in a sentence": "Telugu doesn't write times.",
    "ordinal in a sentence": "Telugu doesn't write ordinals.",
    "ordinal mark ends a sentence": "Telugu doesn't write ordinals.",
}


@pytest.mark.asyncio
@pytest.mark.parametrize(("transform", "language", "written", "spoken"), case_params(CASES))
async def test_case(transform, language, written, spoken):
    assert await TRANSFORMS[transform](written, "*", language) == spoken


@pytest.mark.asyncio
@pytest.mark.parametrize(("written", "by_default", "in_full"), EVERYDAY)
async def test_everyday_sentence(written, by_default, in_full):
    assert await DEFAULT_FORMATTER(written, "*", TE) == by_default
    assert await FULL_FORMATTER(written, "*", TE) == in_full


@pytest.mark.asyncio
@pytest.mark.parametrize(("language", "written", "spoken"), reading_params(READINGS))
async def test_reading(language, written, spoken):
    assert await FULL_FORMATTER(written, "*", language) == spoken


def test_every_category_telugu_writes_has_cases():
    assert Telugu.categories <= categories_with_cases(CASES)
