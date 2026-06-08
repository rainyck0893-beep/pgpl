#!/usr/bin/env python3
"""
Pipeline: tải clip Pexels → tạo video 15 phút → upload YouTube

Usage:
    python main.py              # full pipeline
    python main.py --skip-upload  # chỉ tạo video, không upload
"""
import argparse
import os
import random
import sys
from datetime import datetime

from config import MUSIC_PATH, OUTPUT_DIR, PEXELS_API_KEY, TARGET_DURATION
from video_maker import compile_video, fetch_clips, generate_thumbnail

TITLES = [
    "Xe Do Choi Tren Bai Cat - Xe Tai May Xuc Xe Ben | 15 Phut Vui Cho Be",
    "Xe Do Choi Chay Tren Cat - May Xuc Xe Tai Xe Ben | Kids Toy Cars Sand",
    "Be Choi Do Choi Xe Tren Bai Cat | Xe Tai Vang May Xuc Do Xe Ben Xanh",
]

DESCRIPTION = """\
Xe do choi tren bai cat cho be yeu!

Be se duoc xem cac loai xe do choi vui nhon:
- Xe tai cho hang
- May xuc dat
- Xe ui dat
- Xe ben do cat
- Xe cuu hoa
- Xe canh sat

Video dai 15 phut - phu hop cho be tu 1-5 tuoi.
Mau sac tuoi sang, am thanh vui ve.

#xedochoi #bedochoi #maỵxúc #xetai #sandplay #kidstoycars #toytrucks
"""

TAGS = [
    "xe do choi", "do choi tre em", "may xuc do choi",
    "xe tai do choi", "xe tren cat", "be choi do choi",
    "toy cars sand", "toy trucks", "kids toys", "sandbox play",
    "toy excavator", "toy dump truck", "children toys",
    "xe do choi cho be", "15 phut cho be",
]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--skip-upload", action="store_true",
                        help="Create video only, do not upload to YouTube")
    parser.add_argument("--max-clips", type=int, default=20,
                        help="Max clips to download from Pexels (default: 20)")
    args = parser.parse_args()

    if not PEXELS_API_KEY:
        print("ERROR: PEXELS_API_KEY missing in .env")
        sys.exit(1)

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    # ── Step 1: fetch clips ──────────────────────────────────────────────────
    print("\n[1/3] Fetching clips from Pexels…")
    clips = fetch_clips(PEXELS_API_KEY, max_clips=args.max_clips)
    if not clips:
        print("ERROR: No clips downloaded. Check API key or network.")
        sys.exit(1)

    # ── Step 2: compile video ────────────────────────────────────────────────
    print("\n[2/3] Compiling 15-minute video…")
    video_path = os.path.join(OUTPUT_DIR, f"xe_do_choi_{stamp}.mp4")
    thumb_path = os.path.join(OUTPUT_DIR, f"thumb_{stamp}.jpg")

    compile_video(
        clips_info=clips,
        output_path=video_path,
        target_duration=TARGET_DURATION,
        music_path=MUSIC_PATH if os.path.exists(MUSIC_PATH) else None,
    )
    generate_thumbnail(thumb_path)
    print(f"  Video  : {video_path}")
    print(f"  Thumb  : {thumb_path}")

    if args.skip_upload:
        print("\nDone. (upload skipped)")
        return

    # ── Step 3: upload to YouTube ────────────────────────────────────────────
    print("\n[3/3] Uploading to YouTube…")
    try:
        from youtube_uploader import upload_video
        title = random.choice(TITLES)
        video_id = upload_video(video_path, title, DESCRIPTION, TAGS, thumb_path)
        print(f"\nDone! https://youtube.com/watch?v={video_id}")
    except FileNotFoundError as e:
        print(f"\nSkipping upload: {e}")
        print("To enable upload, see SETUP.md for YouTube API credentials.")


if __name__ == "__main__":
    main()
