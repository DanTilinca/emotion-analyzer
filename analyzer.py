"""
Tokenization strategy:
  - Strip contractions (couldn't -> couldnt) to avoid bad splits.
  - Tokenize into lowercase alphabetical words.
  - POS-tag with NLTK's averaged perceptron tagger.
  - Lemmatize each token with WordNetLemmatizer using the detected POS.
  - If the primary lemma is not in the lexicon, fall back through all four
    POS categories (VERB, ADJ, NOUN, ADV) to maximise lexicon hit rate.
    This is what allows "thrilled" -> "thrill", "frightened" -> "frighten", etc.
"""

import re
from functools import lru_cache
from typing import Dict, Any, List, Tuple

import nltk
from nltk.corpus import wordnet
from nltk.stem import WordNetLemmatizer
from nrclex import NRCLex

# ---------------------------------------------------------------------------
# Lazy NLTK & EmoLex Bootstrapping
# ---------------------------------------------------------------------------
_NLTK_BOOTSTRAPPED = False
_LEMMATIZER = None
_NRC = None
_LEXICON = None

def ensure_nltk_data():
    """Ensure all required NLTK resources are available locally, downloading silently if missing."""
    global _NLTK_BOOTSTRAPPED
    if _NLTK_BOOTSTRAPPED:
        return
    for _pkg in ("wordnet", "averaged_perceptron_tagger_eng", "punkt_tab"):
        try:
            if _pkg == "wordnet":
                nltk.data.find(f"corpora/{_pkg}")
            elif "tagger" in _pkg:
                nltk.data.find(f"taggers/{_pkg}")
            else:
                nltk.data.find(f"tokenizers/{_pkg}")
        except LookupError:
            nltk.download(_pkg, quiet=True)
    _NLTK_BOOTSTRAPPED = True

def _get_lemmatizer():
    """Retrieve the WordNetLemmatizer instance, initializing it lazily on demand."""
    global _LEMMATIZER
    if _LEMMATIZER is None:
        ensure_nltk_data()
        _LEMMATIZER = WordNetLemmatizer()
    return _LEMMATIZER

def _get_lexicon():
    """Retrieve the EmoLex lexicon instance, initializing it lazily on demand."""
    global _LEXICON, _NRC
    if _LEXICON is None:
        ensure_nltk_data()
        _NRC = NRCLex()
        _LEXICON = _NRC.__lexicon__
    return _LEXICON

# Define the standard 8 Plutchik basic emotions
BASIC_EMOTIONS = [
    "joy",
    "sadness",
    "anger",
    "fear",
    "surprise",
    "disgust",
    "trust",
    "anticipation"
]

# POS fallback order: verb first (covers most inflected emotion words), then
# adjective, noun, adverb.
_POS_FALLBACK_ORDER = [wordnet.VERB, wordnet.ADJ, wordnet.NOUN, wordnet.ADV]


def _penn_to_wordnet(penn_tag: str):
    """Map a Penn Treebank POS tag to a WordNet POS constant."""
    if penn_tag.startswith("J"):
        return wordnet.ADJ
    if penn_tag.startswith("V"):
        return wordnet.VERB
    if penn_tag.startswith("R"):
        return wordnet.ADV
    return wordnet.NOUN  # default: noun


@lru_cache(maxsize=8192)
def _best_lemma(word: str, penn_tag: str) -> str:
    """
    Return the lexicon-matching lemma for *word* with the given POS tag.

    Strategy:
      1. Try the lemma produced by the detected POS first.
      2. If that lemma is not in the lexicon, try all other POS categories
         in a fixed fallback order.
      3. If nothing matches, return the primary lemma (no hit is fine).

    Results are cached so repeated words in the same session are free.
    """
    primary_pos = _penn_to_wordnet(penn_tag)
    lemmatizer = _get_lemmatizer()
    lexicon = _get_lexicon()
    primary_lemma = lemmatizer.lemmatize(word, pos=primary_pos)
    if primary_lemma in lexicon:
        return primary_lemma

    for pos in _POS_FALLBACK_ORDER:
        if pos == primary_pos:
            continue
        candidate = lemmatizer.lemmatize(word, pos=pos)
        if candidate in lexicon:
            return candidate

    return primary_lemma  # no lexicon hit found; return primary anyway


_CONTRACTIONS_MAP = {
    "won't": "will not",
    "can't": "cannot",
    "n't": " not",
    "'re": " are",
    "'s": " is",
    "'d": " would",
    "'ll": " will",
    "'ve": " have",
    "'m": " am",
    "i'm": "i am"
}

def expand_contractions(text: str) -> str:
    """Expand standard English contractions to their full forms."""
    if not text:
        return ""
    text = text.lower()
    for key, value in _CONTRACTIONS_MAP.items():
        text = text.replace(key, value)
    return text


def tokenize_and_lemmatize(text: str) -> List[Tuple[str, str]]:
    """
    Tokenize *text* and return a list of (original_token, best_lemma) pairs.

    Steps:
      1. Expand contractions (e.g., "don't" -> "do not", "i'm" -> "i am") to keep context intact.
      2. Lowercase and extract purely alphabetical word tokens.
      3. POS-tag with NLTK's averaged perceptron tagger.
      4. Lemmatize each token using POS-aware lookup with multi-POS fallback.
    """
    if not text:
        return []

    # Expand contractions before tokenising so negations and subjects are preserved
    cleaned = expand_contractions(text)
    tokens = re.findall(r"\b[a-z]+\b", cleaned)

    if not tokens:
        return []

    tagged: List[Tuple[str, str]] = nltk.pos_tag(tokens)
    return [(word, _best_lemma(word, tag)) for word, tag in tagged]


def analyze_emotion(text: str) -> Dict[str, Any]:
    """
    Analyze the emotions present in *text* using EmoLex (via NRCLex).

    Returns a dictionary containing:
        - success (bool): True if at least one basic-emotion word was matched.
        - total_words (int): Total word tokens in the input.
        - matched_words_count (int): Unique original words that matched.
        - matched_words (dict): original_word -> sorted list of emotion categories.
        - raw_counts (dict): Frequency of each basic emotion across all matches.
        - percentages (dict): Percentage score per basic emotion (0.0 to 100.0).
        - dominant_emotions (list): Emotion(s) with the highest percentage.
        - pos_count (int): Total positive valence word matches.
        - neg_count (int): Total negative valence word matches.
        - word_modifiers (dict): original_word -> modifier string ('negated', 'intensified', 'normal')
    """
    # Ensure resources are downloaded and ready
    ensure_nltk_data()
    
    pairs = tokenize_and_lemmatize(text)
    total_words = len(pairs)

    raw_counts = {emotion: 0 for emotion in BASIC_EMOTIONS}
    percentages = {emotion: 0.0 for emotion in BASIC_EMOTIONS}

    if total_words == 0:
        return {
            "success": False,
            "total_words": 0,
            "matched_words_count": 0,
            "matched_words": {},
            "raw_counts": raw_counts,
            "percentages": percentages,
            "dominant_emotions": [],
            "pos_count": 0,
            "neg_count": 0,
            "word_modifiers": {},
        }

    # Negation and Intensifier word sets for rule-based contextual analysis
    NEGATIONS = {
        "not", "no", "never", "none", "neither", "cant", "cannot",
        "dont", "doesnt", "didnt", "isnt", "arent", "wasnt", "werent",
        "without", "lack", "lacking", "hardly", "barely", "scarcely"
    }

    INTENSIFIERS = {
        "very", "extremely", "incredibly", "highly", "deeply", 
        "immensely", "supremely", "absolutely", "really", "so", "dreadfully"
    }

    lexicon = _get_lexicon()
    matched_words: Dict[str, list] = {}
    word_modifiers: Dict[str, str] = {}
    pos_count = 0
    neg_count = 0

    for idx, (original, lemma) in enumerate(pairs):
        cats = lexicon.get(lemma)
        if cats is None:
            continue

        # Look back up to 2 tokens to check for negative modifier or booster
        is_negated = False
        is_boosted = False

        if idx > 0 and pairs[idx - 1][0] in NEGATIONS:
            is_negated = True
        elif idx > 1 and pairs[idx - 2][0] in NEGATIONS:
            is_negated = True

        if not is_negated:
            if idx > 0 and pairs[idx - 1][0] in INTENSIFIERS:
                is_boosted = True
            elif idx > 1 and pairs[idx - 2][0] in INTENSIFIERS:
                is_boosted = True

        # Record original token mapped to all categories and its modifier state
        if original not in matched_words:
            matched_words[original] = sorted(cats)
            if is_negated:
                word_modifiers[original] = "negated"
            elif is_boosted:
                word_modifiers[original] = "intensified"
            else:
                word_modifiers[original] = "normal"

        # Determine scoring weight
        weight = 2 if is_boosted else 1

        # Accumulate scores based on negation/intensity
        for cat in cats:
            if is_negated:
                # Omit basic emotions entirely for negated tokens (e.g. "not sad" doesn't count as sadness)
                # Invert valences to reverse the sentiment polarity dynamically
                if cat == "positive":
                    neg_count += 1
                elif cat == "negative":
                    pos_count += 1
            else:
                # Regular or Intensified path
                if cat in raw_counts:
                    raw_counts[cat] += weight
                if cat == "positive":
                    pos_count += weight
                elif cat == "negative":
                    neg_count += weight

    matched_words_count = len(matched_words)
    total_emotion_matches = sum(raw_counts.values())
    success = matched_words_count > 0

    if success and total_emotion_matches > 0:
        for emotion, count in raw_counts.items():
            percentages[emotion] = round((count / total_emotion_matches) * 100.0, 2)
        max_pct = max(percentages.values())
        dominant_emotions = [e for e, p in percentages.items() if p == max_pct and p > 0]
    else:
        dominant_emotions = []

    return {
        "success": success,
        "total_words": total_words,
        "matched_words_count": matched_words_count,
        "matched_words": matched_words,
        "raw_counts": raw_counts,
        "percentages": percentages,
        "dominant_emotions": dominant_emotions,
        "pos_count": pos_count,
        "neg_count": neg_count,
        "word_modifiers": word_modifiers,
    }
