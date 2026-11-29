"""Check real Gemini recognition on your own photos:
   python scripts/test_gemini.py photo1.jpg photo2.png
Needs GEMINI_API_KEY (and optionally GEMINI_MODEL) in backend/.env"""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")
import ai_service

for p in sys.argv[1:] or []:
    try:
        img, mime = ai_service.prepare_image(Path(p).read_bytes(), p)
        print(p, "->", json.dumps(ai_service.analyze_image(img, mime), indent=2))
    except Exception as e:  # noqa: BLE001
        print(p, "-> FAILED:", type(e).__name__, e)
if len(sys.argv) < 2:
    print("Usage: python scripts/test_gemini.py <image> [<image> ...]")
