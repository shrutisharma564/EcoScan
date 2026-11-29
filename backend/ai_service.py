
"""Gemini integration (backend only). Never returns fake AI output."""
import io
import json
import os
import re

from PIL import Image, UnidentifiedImageError
from carbon_calculator import CATEGORIES, MATERIALS

MAX_BYTES = 5 * 1024 * 1024
ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}
ALLOWED_EXT = {".jpg", ".jpeg", ".png", ".webp"}


class AIError(Exception):
    pass


class ImageError(ValueError):
    pass


class NotClothingError(Exception):
    pass


def prepare_image(raw: bytes, filename: str):
    """Validate type/size/content, resize safely, re-encode as JPEG."""
    if not raw:
        raise ImageError("Empty file")

    if len(raw) > MAX_BYTES:
        raise ImageError("Image is larger than 5 MB")

    ext = os.path.splitext(filename or "")[1].lower()

    if ext not in ALLOWED_EXT:
        raise ImageError("Only JPG, JPEG, PNG and WEBP images are allowed")

    try:
        img = Image.open(io.BytesIO(raw))
        img.verify()

        img = Image.open(io.BytesIO(raw))

        if img.format not in ALLOWED_FORMATS:
            raise ImageError("Unsupported image content")

        img.thumbnail((1024, 1024))
        img = img.convert("RGB")

    except (UnidentifiedImageError, OSError, SyntaxError):
        raise ImageError("File is not a valid image")

    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=88)

    return buf.getvalue(), "image/jpeg"


PROMPT = f"""You are a clothing recognition system. Look at the image and respond with ONLY a JSON object, no markdown.
Keys:
"is_clothing": true/false (a garment is the main subject),
"category": one of {CATEGORIES},
"subcategory": short text (e.g. casual wear),
"color": main colour,
"material": one of {MATERIALS}. Use "unknown" if the fabric cannot be reliably identified visually,
"material_confidence": "low" | "medium" | "high",
"pattern": e.g. plain, striped, printed,
"description": short one-line description."""


def _parse(text: str) -> dict:
    text = re.sub(
        r"^```(?:json)?|```$",
        "",
        (text or "").strip(),
        flags=re.M
    ).strip()

    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        raise AIError("AI returned an invalid response")

    if not isinstance(data, dict):
        raise AIError("AI returned an invalid response")

    return data


def validate_result(data: dict) -> dict:
    if data.get("is_clothing") is not True:
        raise NotClothingError("No clothing item detected in the image")

    category = str(data.get("category", "other")).lower().strip()
    material = str(data.get("material", "unknown")).lower().strip()
    conf = str(data.get("material_confidence", "low")).lower().strip()

    clean = lambda k, n=80: str(data.get(k, "") or "")[:n]

    return {
        "category": category if category in CATEGORIES else "other",
        "subcategory": clean("subcategory"),
        "color": clean("color", 40),
        "material": material if material in MATERIALS else "unknown",
        "material_confidence": conf if conf in {"low", "medium", "high"} else "low",
        "pattern": clean("pattern", 40),
        "description": clean("description", 160),
    }


def analyze_image(image_bytes: bytes, mime: str) -> dict:
    key = os.getenv("GEMINI_API_KEY")

    if not key or key == "your_actual_api_key":
        raise AIError("AI service is not configured on the server")

    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=key)

        resp = client.models.generate_content(
            model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
            contents=[
                types.Part.from_bytes(data=image_bytes, mime_type=mime),
                PROMPT
            ],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0
            ),
        )

        response_text = resp.text

    except Exception as e:
        print(f"Gemini API Error: {type(e).__name__}: {e}")
        raise AIError("AI service is temporarily unavailable. Please retry.")

    return validate_result(_parse(response_text))
