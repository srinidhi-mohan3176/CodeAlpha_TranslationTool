"""
translator.py
-------------
Translation logic, kept separate from the Flask routes so it is easy to
test and to swap for another provider (e.g. Microsoft Translator).

Uses the `deep-translator` library, which calls Google Translate and
needs no API key.
"""

from deep_translator import GoogleTranslator
from deep_translator.exceptions import (
    NotValidPayload,
    NotValidLength,
    TranslationNotFound,
    RequestError,
    TooManyRequests,
    LanguageNotSupportedException,
)

# Supported languages: display name -> Google language code.
# "auto" is only valid as a SOURCE language (auto-detect).
LANGUAGES = {
    "Afrikaans": "af", "Arabic": "ar", "Bengali": "bn", "Bulgarian": "bg",
    "Chinese (Simplified)": "zh-CN", "Chinese (Traditional)": "zh-TW",
    "Croatian": "hr", "Czech": "cs", "Danish": "da", "Dutch": "nl",
    "English": "en", "Filipino": "tl", "Finnish": "fi", "French": "fr",
    "German": "de", "Greek": "el", "Gujarati": "gu", "Hebrew": "iw",
    "Hindi": "hi", "Hungarian": "hu", "Indonesian": "id", "Italian": "it",
    "Japanese": "ja", "Kannada": "kn", "Korean": "ko", "Malay": "ms",
    "Malayalam": "ml", "Marathi": "mr", "Nepali": "ne", "Norwegian": "no",
    "Persian": "fa", "Polish": "pl", "Portuguese": "pt", "Punjabi": "pa",
    "Romanian": "ro", "Russian": "ru", "Serbian": "sr", "Sinhala": "si",
    "Spanish": "es", "Swahili": "sw", "Swedish": "sv", "Tamil": "ta",
    "Telugu": "te", "Thai": "th", "Turkish": "tr", "Ukrainian": "uk",
    "Urdu": "ur", "Vietnamese": "vi",
}

VALID_TARGET_CODES = set(LANGUAGES.values())
VALID_SOURCE_CODES = VALID_TARGET_CODES | {"auto"}


class TranslationError(Exception):
    """Raised with a user-friendly message when translation fails."""


def translate_text(text, source, target):
    """
    Translate `text` from `source` to `target`.

    Args:
        text (str): text to translate.
        source (str): language code or "auto".
        target (str): language code.

    Returns:
        str: translated text.

    Raises:
        TranslationError: with a message that is safe to show the user.
    """
    if source not in VALID_SOURCE_CODES:
        raise TranslationError("Unsupported source language.")
    if target not in VALID_TARGET_CODES:
        raise TranslationError("Unsupported target language.")

    # Nothing to do if the user picked the same language on both sides.
    if source == target:
        return text

    try:
        result = GoogleTranslator(source=source, target=target).translate(text)
    except (NotValidPayload, NotValidLength):
        raise TranslationError("The text is empty or too long to translate.")
    except TooManyRequests:
        raise TranslationError("Too many requests. Please wait a moment and try again.")
    except (TranslationNotFound, LanguageNotSupportedException):
        raise TranslationError("Could not translate this text. Try different wording or languages.")
    except RequestError:
        raise TranslationError("Could not reach the translation service. Check your internet connection.")
    except Exception:
        raise TranslationError("Unexpected translation error. Please try again.")

    if not result:
        raise TranslationError("The service returned no translation. Please try again.")
    return result
