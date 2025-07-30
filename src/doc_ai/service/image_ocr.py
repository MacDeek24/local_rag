from PIL import Image
import pytesseract

def extract_text(image_path):
    try:
        lang_codes = [
            "afr", "sqi", "ara", "bul", "cat", "hrv", "ces", "dan", "nld", "eng",
            "est", "fil", "fin", "fra", "deu", "ell", "heb", "hin", "hun", "isl", "ind", "ita",
            "jpn", "kor", "lav", "lit", "mkd", "mar", "nep", "nor", "pol", "por", "pan", "ron",
            "rus", "srp", "slk", "slv", "swe", "tgl", "tam", "tel", "tha", "tur", "ukr", "vie", "yid",
            "kan", "khm", "osd", "spa", "chi_sim", "msa", "lao", "ben",
            "bel", "mal", "fas", "guj", "hye", "srp_latn"
        ]
        lang_str = "+".join(lang_codes)

        image = Image.open(image_path)
        text = pytesseract.image_to_string(image, lang=lang_str)
        return text
    except Exception as e:
        raise RuntimeError(f"Error in extract_text: {e}")
