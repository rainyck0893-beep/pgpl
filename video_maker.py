import os
import random
from pathlib import Path

import numpy as np
import requests
from PIL import Image, ImageDraw, ImageFont
from moviepy import (
    AudioFileClip,
    CompositeVideoClip,
    ImageClip,
    VideoFileClip,
    afx,
    concatenate_videoclips,
)

from config import (
    CLIPS_DIR,
    MAX_SEGMENT_DURATION,
    SEARCH_QUERIES,
    TARGET_FPS,
    TARGET_HEIGHT,
    TARGET_WIDTH,
    VEHICLE_LABELS,
)

FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FALLBACK_FONT = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def _get_font(size):
    for path in [FONT_PATH, FALLBACK_FONT]:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


# ── Pexels helpers ──────────────────────────────────────────────────────────

def _search_pexels(api_key, query, per_page=5):
    try:
        resp = requests.get(
            "https://api.pexels.com/videos/search",
            headers={"Authorization": api_key},
            params={"query": query, "per_page": per_page, "size": "medium"},
            timeout=30,
        )
        if resp.status_code == 403:
            print(
                "\n  [pexels] 403 Forbidden – API key bị giới hạn domain.\n"
                "  Fix: Vào https://www.pexels.com/api/ → API key settings\n"
                "       → xóa trắng ô 'Domain / Origin' để cho phép mọi nguồn.\n"
            )
            return []
        return resp.json().get("videos", [])
    except Exception as e:
        print(f"  [pexels] search error '{query}': {e}")
        return []


def _pick_file(video_files):
    suitable = [f for f in video_files if 640 <= f.get("width", 0) <= 1280]
    if suitable:
        return max(suitable, key=lambda f: f.get("width", 0))
    return video_files[0] if video_files else None


def _download(url, dest):
    try:
        r = requests.get(url, stream=True, timeout=120)
        with open(dest, "wb") as fh:
            for chunk in r.iter_content(8192):
                fh.write(chunk)
        return True
    except Exception as e:
        print(f"  [download] error: {e}")
        return False


def fetch_clips(api_key, max_clips=20):
    Path(CLIPS_DIR).mkdir(parents=True, exist_ok=True)
    results = []

    for query in SEARCH_QUERIES:
        if len(results) >= max_clips:
            break
        print(f"  Searching Pexels: '{query}'")
        videos = _search_pexels(api_key, query)

        for video in videos:
            if len(results) >= max_clips:
                break
            if video.get("duration", 0) < 4:
                continue

            vfile = _pick_file(video.get("video_files", []))
            if not vfile:
                continue

            dest = os.path.join(CLIPS_DIR, f"clip_{video['id']}.mp4")
            if not os.path.exists(dest):
                print(f"    Downloading {video['id']} ({video['duration']}s)…")
                if not _download(vfile["link"], dest):
                    continue

            results.append({"path": dest, "duration": video["duration"]})

    print(f"  Total clips ready: {len(results)}")
    return results


# ── Overlay helpers ─────────────────────────────────────────────────────────

def _make_label_frame(text, color, width=TARGET_WIDTH, height=110):
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    font = _get_font(60)

    cx = width // 2
    draw.text((cx + 3, 13), text, font=font, fill=(0, 0, 0, 200), anchor="mt")
    draw.text((cx, 10), text, font=font, fill=(*color, 255), anchor="mt")

    return np.array(img)


def _make_intro_frame(width=TARGET_WIDTH, height=TARGET_HEIGHT):
    img = Image.new("RGB", (width, height), (255, 160, 0))
    draw = ImageDraw.Draw(img)

    for size, text, y, color in [
        (80, "XE DO CHOI TREN BAI CAT", 180, (255, 255, 255)),
        (55, "Cho Be Yeu | 15 Phut Vui", 290, (80, 30, 0)),
        (45, "Xe Tai  May Xuc  Xe Ben  Xe Ui", 380, (255, 255, 255)),
    ]:
        draw.text((width // 2, y), text, font=_get_font(size),
                  fill=color, anchor="mt")

    return np.array(img)


# ── Main compilation ─────────────────────────────────────────────────────────

def _process_segment(raw_clip, label, color, max_dur):
    dur = min(raw_clip.duration, max_dur)
    clip = raw_clip.subclipped(0, dur).resized(height=TARGET_HEIGHT)

    if clip.w > TARGET_WIDTH:
        x1 = (clip.w - TARGET_WIDTH) // 2
        clip = clip.cropped(x1=x1, x2=x1 + TARGET_WIDTH)

    overlay = (
        ImageClip(_make_label_frame(label, color, width=clip.w), duration=dur)
        .with_position(("center", clip.h - 120))
    )
    return CompositeVideoClip([clip, overlay])


def compile_video(clips_info, output_path, target_duration=900, music_path=None):
    if not clips_info:
        raise ValueError("No clips available to compile.")

    raw_clips = []
    for info in clips_info:
        try:
            raw_clips.append(VideoFileClip(info["path"]))
        except Exception as e:
            print(f"  Could not load {info['path']}: {e}")

    if not raw_clips:
        raise ValueError("All clip loads failed.")

    random.shuffle(raw_clips)

    # 3-second intro card
    intro = ImageClip(_make_intro_frame(), duration=3).with_fps(TARGET_FPS)
    segments = [intro]
    total = 3.0
    idx = 0
    label_idx = 0

    while total < target_duration:
        raw = raw_clips[idx % len(raw_clips)]
        label, color = VEHICLE_LABELS[label_idx % len(VEHICLE_LABELS)]
        remaining = target_duration - total
        seg = _process_segment(raw, label, color, min(MAX_SEGMENT_DURATION, remaining))
        segments.append(seg)
        total += seg.duration
        idx += 1
        label_idx += 1

    print(f"  {len(segments)} segments → {total:.0f}s ({total/60:.1f} min)")

    final = concatenate_videoclips(segments, method="compose")

    if music_path and os.path.exists(music_path):
        audio = AudioFileClip(music_path).with_volume_scaled(0.25)
        if audio.duration < final.duration:
            audio = audio.with_effects([afx.AudioLoop(duration=final.duration)])
        else:
            audio = audio.subclipped(0, final.duration)
        final = final.with_audio(audio)

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    final.write_videofile(
        output_path,
        fps=TARGET_FPS,
        codec="libx264",
        audio_codec="aac",
        bitrate="2000k",
        threads=4,
        logger="bar",
    )

    for c in raw_clips:
        c.close()

    return output_path


# ── Thumbnail ────────────────────────────────────────────────────────────────

def generate_thumbnail(output_path):
    img = Image.new("RGB", (1280, 720), (255, 200, 30))
    draw = ImageDraw.Draw(img)

    draw.rectangle([0, 0, 1280, 720], fill=(255, 200, 30))
    draw.rectangle([30, 30, 1250, 690], outline=(255, 100, 0), width=15)

    for size, text, color, y in [
        (90, "XE DO CHOI", (220, 40, 0), 120),
        (70, "TREN BAI CAT", (30, 80, 200), 240),
        (60, "15 PHUT VUI", (0, 140, 50), 340),
        (50, "CHO BE YEU", (150, 0, 200), 430),
    ]:
        draw.text((640, y), text, font=_get_font(size), fill=color, anchor="mt")

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    img.save(output_path, "JPEG", quality=95)
    return output_path
