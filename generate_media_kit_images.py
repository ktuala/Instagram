"""
@tautuafitness Media Kit Image Generator
Uses Google Gemini Imagen 3 to generate professional visual assets
for Ki'a Tuala's brand partnership media kit.

Usage:
    pip install google-genai pillow
    export GEMINI_API_KEY="your_api_key_here"
    python generate_media_kit_images.py
"""

import os
import base64
import json
from pathlib import Path
from datetime import datetime

try:
    from google import genai
    from google.genai import types
except ImportError:
    raise SystemExit(
        "google-genai not installed. Run: pip install google-genai"
    )

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

API_KEY = os.environ.get("GEMINI_API_KEY")
if not API_KEY:
    raise SystemExit(
        "Set your Gemini API key: export GEMINI_API_KEY='your_key_here'\n"
        "Get one free at https://aistudio.google.com/app/apikey"
    )

OUTPUT_DIR = Path("media_kit_assets")
OUTPUT_DIR.mkdir(exist_ok=True)

client = genai.Client(api_key=API_KEY)
IMAGEN_MODEL = "imagen-3.0-generate-002"

# ---------------------------------------------------------------------------
# Brand prompts
# ---------------------------------------------------------------------------

ASSETS = [
    {
        "filename": "hero_banner.png",
        "label": "Hero Banner",
        "prompt": (
            "Professional fitness influencer media kit hero banner. "
            "A powerful Polynesian man in his 30s, athletic build, wearing a tactical fitness outfit "
            "and a firefighter/paramedic badge on his chest, standing confidently with arms crossed. "
            "Background blends dark navy and deep red gradient with subtle Polynesian tribal pattern overlay. "
            "Bold white text area on the left side reads '@tautuafitness'. "
            "Cinematic lighting, high-end sports photography aesthetic, ultra-sharp, 4K quality, "
            "wide 16:9 banner format, commercial grade, brand partnership ready."
        ),
        "aspect_ratio": "16:9",
        "count": 1,
    },
    {
        "filename": "profile_card.png",
        "label": "Profile Card",
        "prompt": (
            "Premium social media influencer profile card design for @tautuafitness. "
            "Polynesian man in his 30s, muscular and professional, wearing a dark athletic polo "
            "next to folded firefighter/paramedic gear. Warm confident smile, shot from chest up. "
            "Clean white card background with dark charcoal and burnt orange accent borders. "
            "Space at the bottom for statistics. "
            "Lifestyle fitness brand aesthetic, studio lighting, sharp focus, magazine quality, "
            "square 1:1 format."
        ),
        "aspect_ratio": "1:1",
        "count": 1,
    },
    {
        "filename": "stats_background.png",
        "label": "Stats Section Background",
        "prompt": (
            "Abstract background texture for a fitness brand media kit statistics section. "
            "Dark charcoal base (#1a1a2e) with subtle Polynesian tapa cloth geometric patterns "
            "in deep navy and burnt orange. "
            "Faint topographic lines suggesting strength and endurance. "
            "Clean minimal areas for overlaid white text statistics. "
            "No people, no text. High-end brand design, smooth gradients, "
            "wide 16:9 landscape format, print-ready 300dpi quality."
        ),
        "aspect_ratio": "16:9",
        "count": 1,
    },
    {
        "filename": "partnership_header.png",
        "label": "Partnership Opportunities Header",
        "prompt": (
            "Professional brand partnership section header image for a fitness influencer media kit. "
            "Flat-lay product photography style: tactical gear, protein supplement containers, "
            "resistance bands, a firefighter helmet, and a family photo frame artfully arranged "
            "on a dark slate surface. Burnt orange and navy color accents. "
            "Commercial photography lighting, overhead shot, clean composition, "
            "wide 16:9 format, luxury brand aesthetic, no text."
        ),
        "aspect_ratio": "16:9",
        "count": 1,
    },
    {
        "filename": "ugc_showcase.png",
        "label": "UGC Ad Package Showcase",
        "prompt": (
            "Social media UGC ad creative mockup for a fitness brand. "
            "A focused Polynesian man in his 30s with an athletic build, "
            "drinking from a branded supplement shaker bottle post-workout in a garage gym setting. "
            "Natural authentic lighting, candid lifestyle feel, "
            "tactical equipment visible in background, American flag subtly present. "
            "Raw authentic energy, first-responder lifestyle, "
            "vertical 9:16 format, Instagram Reels/TikTok style, professional yet authentic."
        ),
        "aspect_ratio": "9:16",
        "count": 1,
    },
    {
        "filename": "email_header_banner.png",
        "label": "Cold Outreach Email Header",
        "prompt": (
            "Clean professional email header banner for a fitness influencer brand pitch. "
            "Minimalist design: dark navy background with a thin burnt orange accent line at the top. "
            "Center-aligned composition with subtle Polynesian triangle pattern watermark. "
            "Space for a circular profile photo placeholder on the left. "
            "Space for name and handle text on the right. "
            "No actual text or photos included — clean placeholder zones only. "
            "Corporate yet warm, wide 3:1 banner format, crisp digital design."
        ),
        "aspect_ratio": "3:4",
        "count": 1,
    },
]

# ---------------------------------------------------------------------------
# Generation
# ---------------------------------------------------------------------------

def generate_asset(asset: dict) -> Path | None:
    output_path = OUTPUT_DIR / asset["filename"]
    print(f"  Generating: {asset['label']}...", end=" ", flush=True)

    try:
        response = client.models.generate_images(
            model=IMAGEN_MODEL,
            prompt=asset["prompt"],
            config=types.GenerateImagesConfig(
                number_of_images=asset["count"],
                aspect_ratio=asset["aspect_ratio"],
                safety_filter_level="block_only_high",
                person_generation="allow_adult",
            ),
        )

        if not response.generated_images:
            print("SKIPPED (filtered by safety)")
            return None

        image_data = response.generated_images[0].image.image_bytes
        with open(output_path, "wb") as f:
            f.write(image_data)

        size_kb = output_path.stat().st_size // 1024
        print(f"saved ({size_kb} KB) -> {output_path}")
        return output_path

    except Exception as e:
        print(f"ERROR: {e}")
        return None


def main():
    print("\n=== @tautuafitness Media Kit Image Generator ===")
    print(f"Model  : {IMAGEN_MODEL}")
    print(f"Output : {OUTPUT_DIR.resolve()}")
    print(f"Assets : {len(ASSETS)}")
    print("=" * 50)

    generated = []
    failed = []

    for asset in ASSETS:
        path = generate_asset(asset)
        if path:
            generated.append({"label": asset["label"], "file": str(path)})
        else:
            failed.append(asset["label"])

    # Write manifest
    manifest = {
        "brand": "@tautuafitness",
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "model": IMAGEN_MODEL,
        "assets": generated,
        "failed": failed,
    }
    manifest_path = OUTPUT_DIR / "manifest.json"
    with open(manifest_path, "w") as f:
        json.dump(manifest, f, indent=2)

    print("\n--- Summary ---")
    print(f"Generated : {len(generated)}/{len(ASSETS)}")
    if failed:
        print(f"Failed    : {', '.join(failed)}")
    print(f"Manifest  : {manifest_path}")
    print("\nNext steps:")
    print("  1. Open media_kit_assets/ to review all images")
    print("  2. Drop them into your Google Slides / Notion media kit")
    print("  3. Replace placeholder brackets with your real analytics numbers")
    print("  4. Send the media kit link in your cold outreach emails\n")


if __name__ == "__main__":
    main()
