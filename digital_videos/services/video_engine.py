import os
import io
import re
import math
import struct
import shutil
import base64
import logging
import tempfile
import threading
import subprocess
from concurrent.futures import ThreadPoolExecutor

from PIL import Image, ImageDraw, ImageFont, ImageColor, ImageFilter, ImageChops
import requests
from django.conf import settings
from django.db import close_old_connections

from .character_motion import CharacterMotionEngine
from .particle_engine import ParticleDynamicsEngine
from .ai_choreographer import AIEventChoreographer
from .character_library import CharacterLibrary

logger = logging.getLogger(__name__)


def _load_font(font_family=None, font_size=48):
    """
    Resolves and loads TrueType/OpenType font or falls back to system / Pillow default.
    """
    font_size = max(12, int(font_size))
    search_dirs = [
        "C:\\Windows\\Fonts",
        os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Fonts'),
        "/usr/share/fonts",
        "/usr/share/fonts/truetype",
        "/usr/local/share/fonts",
    ]

    candidates = []
    if font_family:
        cand_name = str(font_family).lower().replace(' ', '')
        candidates.extend([f"{cand_name}.ttf", f"{font_family}.ttf"])
        if any(k in cand_name for k in ['villa', 'serif', 'script', 'royal', 'gold', 'stay']):
            candidates.extend(['georgia.ttf', 'times.ttf', 'palabi.ttf'])
        elif 'sans' in cand_name:
            candidates.extend(['arial.ttf', 'segoeui.ttf', 'calibri.ttf'])

    candidates.extend(['georgia.ttf', 'arial.ttf', 'segoeui.ttf', 'calibri.ttf', 'times.ttf', 'DejaVuSans.ttf'])

    for d in search_dirs:
        if os.path.isdir(d):
            for cand in candidates:
                fp = os.path.join(d, cand)
                if os.path.exists(fp):
                    try:
                        return ImageFont.truetype(fp, font_size)
                    except Exception:
                        continue

    try:
        return ImageFont.load_default(size=font_size)
    except TypeError:
        return ImageFont.load_default()


def _wrap_text_to_width(text, font, max_width, draw):
    """
    Splits and wraps multiline or long text to stay within the designated pixel width.
    """
    lines = []
    for raw_line in str(text).split('\n'):
        words = raw_line.split(' ')
        current_line = []
        for word in words:
            if not word:
                continue
            test_line = ' '.join(current_line + [word]) if current_line else word
            bbox = draw.textbbox((0, 0), test_line, font=font)
            line_w = bbox[2] - bbox[0]
            if line_w <= max_width or not current_line:
                current_line.append(word)
            else:
                lines.append(' '.join(current_line))
                current_line = [word]
        if current_line:
            lines.append(' '.join(current_line))
        elif not lines:
            lines.append('')
    return '\n'.join(lines)


def _parse_color(color_spec, default=(255, 255, 255, 255)):
    """
    Safely converts color strings (hex, rgb, named) to RGBA tuples.
    """
    if not color_spec:
        return default
    if isinstance(color_spec, (tuple, list)):
        if len(color_spec) == 3:
            return (int(color_spec[0]), int(color_spec[1]), int(color_spec[2]), 255)
        elif len(color_spec) >= 4:
            return (int(color_spec[0]), int(color_spec[1]), int(color_spec[2]), int(color_spec[3]))
    try:
        rgb = ImageColor.getrgb(str(color_spec).strip())
        if len(rgb) == 3:
            return (rgb[0], rgb[1], rgb[2], 255)
        return rgb
    except Exception:
        return default


def _load_image_from_source(source):
    """
    Loads a PIL Image from a data URI, local media path, or remote URL.
    Returns None if loading fails.
    """
    if not source:
        return None

    source_str = str(source).strip()

    # 1. Base64 Data URI
    if source_str.startswith('data:image'):
        try:
            encoded = source_str.split(',', 1)[1] if ',' in source_str else source_str
            data = base64.b64decode(encoded)
            return Image.open(io.BytesIO(data)).convert('RGBA')
        except Exception as e:
            logger.warning(f"Failed decoding base64 image: {e}")
            return None

    # 2. Local media path or file
    local_src = source_str
    if local_src.startswith('http://') or local_src.startswith('https://'):
        if '127.0.0.1' in local_src or 'localhost' in local_src:
            local_src = '/' + '/'.join(local_src.split('/')[3:])

    local_candidates = []
    if os.path.isabs(local_src):
        local_candidates.append(local_src)
    if local_src.startswith('/') or local_src.startswith('\\'):
        # Check relative to MEDIA_ROOT
        clean_rel = local_src.lstrip('/\\').replace('media/', '', 1)
        local_candidates.append(os.path.join(settings.MEDIA_ROOT, clean_rel))
        local_candidates.append(os.path.join(settings.MEDIA_ROOT, local_src.lstrip('/\\')))
        local_candidates.append(os.path.join(settings.BASE_DIR, local_src.lstrip('/\\')))
    else:
        local_candidates.append(os.path.join(settings.MEDIA_ROOT, local_src.replace('media/', '', 1)))
        if local_src not in local_candidates:
            local_candidates.append(local_src)

    for p in local_candidates:
        if os.path.exists(p) and os.path.isfile(p):
            try:
                return Image.open(p).convert('RGBA')
            except Exception as e:
                logger.warning(f"Failed opening local image at {p}: {e}")

    # 3. HTTP / HTTPS URL
    if source_str.startswith('http://') or source_str.startswith('https://'):
        try:
            resp = requests.get(source_str, timeout=6)
            if resp.status_code == 200:
                return Image.open(io.BytesIO(resp.content)).convert('RGBA')
        except Exception as e:
            logger.warning(f"Failed downloading image from {source_str}: {e}")

    return None


def _write_iso_mp4_container(output_path, jpeg_frames, width=1080, height=1920, fps=2):
    """
    Encodes JPEG frames into a conforming ISO Base Media File Format (MP4) container
    completely natively in pure Python without external dependencies.
    """
    def box(btype, data):
        return struct.pack('>I', len(data) + 8) + btype + data

    def full_box(btype, version, flags, data):
        return struct.pack('>I', len(data) + 12) + btype + struct.pack('>B', version) + flags + data

    # 1. ftyp box
    ftyp = box(b'ftyp', b'mp42' + struct.pack('>I', 0) + b'mp42isomavc1')

    # 2. mdat box
    mdat_payload = b''.join(jpeg_frames)
    mdat = box(b'mdat', mdat_payload)

    # 3. moov box
    timescale = 1000
    frame_count = max(1, len(jpeg_frames))
    duration = int(frame_count * (timescale / max(1, fps)))
    sample_delta = int(timescale / max(1, fps))

    mvhd = full_box(
        b'mvhd', 0, b'\x00\x00\x00',
        struct.pack('>IIII', 0, 0, timescale, duration) +
        struct.pack('>I', 0x00010000) +  # rate 1.0
        struct.pack('>h', 0x0100) +      # volume 1.0
        b'\x00\x00' +
        struct.pack('>II', 0, 0) +
        struct.pack('>9I', 0x00010000, 0, 0, 0, 0x00010000, 0, 0, 0, 0x40000000) +
        b'\x00' * 24 +
        struct.pack('>I', 2)             # next_track_id
    )

    tkhd = full_box(
        b'tkhd', 0, b'\x00\x00\x0f',
        struct.pack('>IIII', 0, 0, 1, 0) +
        struct.pack('>I', duration) +
        struct.pack('>II', 0, 0) +
        struct.pack('>h', 0) +
        struct.pack('>h', 0) +
        struct.pack('>h', 0) +
        b'\x00\x00' +
        struct.pack('>9I', 0x00010000, 0, 0, 0, 0x00010000, 0, 0, 0, 0x40000000) +
        struct.pack('>II', int(width) << 16, int(height) << 16)
    )

    mdhd = full_box(
        b'mdhd', 0, b'\x00\x00\x00',
        struct.pack('>IIII', 0, 0, timescale, duration) +
        struct.pack('>H', 0x55c4) +      # 'und'
        b'\x00\x00'
    )

    hdlr = full_box(
        b'hdlr', 0, b'\x00\x00\x00',
        struct.pack('>I', 0) +
        b'vide' +
        b'\x00' * 12 +
        b'Video Invitation Engine\x00'
    )

    vmhd = full_box(
        b'vmhd', 0, b'\x00\x00\x01',
        struct.pack('>H', 0) +
        struct.pack('>HHH', 0, 0, 0)
    )

    url_box = full_box(b'url ', 0, b'\x00\x00\x01', b'')
    dref = full_box(b'dref', 0, b'\x00\x00\x00', struct.pack('>I', 1) + url_box)
    dinf = box(b'dinf', dref)

    compressor_name = b'\x17Video Invitation Engine' + b'\x00' * 8
    stsd_entry = box(
        b'jpeg',
        b'\x00' * 6 + struct.pack('>H', 1) +
        struct.pack('>HH', 0, 0) +
        struct.pack('>3I', 0, 0, 0) +
        struct.pack('>HH', width, height) +
        struct.pack('>II', 0x00480000, 0x00480000) +
        struct.pack('>I', 0) +
        struct.pack('>H', 1) +
        compressor_name[:32] +
        struct.pack('>H', 0x0018) +
        struct.pack('>h', -1)
    )
    stsd = full_box(b'stsd', 0, b'\x00\x00\x00', struct.pack('>I', 1) + stsd_entry)

    stts = full_box(
        b'stts', 0, b'\x00\x00\x00',
        struct.pack('>I', 1) +
        struct.pack('>II', frame_count, sample_delta)
    )

    stsc = full_box(
        b'stsc', 0, b'\x00\x00\x00',
        struct.pack('>I', 1) +
        struct.pack('>III', 1, 1, 1)
    )

    stsz_payload = struct.pack('>II', 0, frame_count)
    for frame in jpeg_frames:
        stsz_payload += struct.pack('>I', len(frame))
    stsz = full_box(b'stsz', 0, b'\x00\x00\x00', stsz_payload)

    offset = len(ftyp) + 8
    stco_payload = struct.pack('>I', frame_count)
    for frame in jpeg_frames:
        stco_payload += struct.pack('>I', offset)
        offset += len(frame)
    stco = full_box(b'stco', 0, b'\x00\x00\x00', stco_payload)

    stbl = box(b'stbl', stsd + stts + stsc + stsz + stco)
    minf = box(b'minf', vmhd + dinf + stbl)
    mdia = box(b'mdia', mdhd + hdlr + minf)
    trak = box(b'trak', tkhd + mdia)
    moov = box(b'moov', mvhd + trak)

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    with open(output_path, 'wb') as f:
        f.write(ftyp)
        f.write(mdat)
        f.write(moov)


class VideoInvitationEngine:
    """
    Native Digital Video Invitation backend rendering engine.
    Composites 1080x1920 normalized scenes, renders dynamic text overlays,
    overlays couple circular face cutouts, applies watermarks, and encodes MP4 video.
    """

    _progress_lock = threading.Lock()
    _progress_data = {}
    _executor = ThreadPoolExecutor(max_workers=2)

    @classmethod
    def set_project_progress(cls, project_id, progress, stage, status='processing', video_url=None):
        with cls._progress_lock:
            cls._progress_data[project_id] = {
                'progress': int(progress),
                'stage': stage,
                'status': status,
                'video_url': video_url or '',
            }

    @classmethod
    def get_project_progress(cls, project_id):
        with cls._progress_lock:
            return cls._progress_data.get(project_id, {}).copy()

    @classmethod
    def render_text_overlay(cls, clip_data, canvas_width=1080, canvas_height=1920):
        """
        Renders a transparent RGBA overlay for all text items in clip_data['textList'].
        Supports normalized 1080x1920 coordinates (top, left), fontSize, fontFamily,
        hex/RGBA colors, drop-shadows, and text wrapping.
        """
        overlay = Image.new('RGBA', (canvas_width, canvas_height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)

        # Retrieve text items (supporting textList, text, or userText)
        text_items = []
        if isinstance(clip_data, dict):
            if 'textList' in clip_data and isinstance(clip_data['textList'], list):
                text_items = clip_data['textList']
            elif 'text' in clip_data and isinstance(clip_data['text'], list):
                text_items = clip_data['text']
            elif 'userText' in clip_data and clip_data['userText']:
                text_items = [{'text': clip_data['userText'], 'top': 960, 'left': 540, 'fontSize': 54}]

        scale_x = canvas_width / 1080.0
        scale_y = canvas_height / 1920.0
        avg_scale = (scale_x + scale_y) / 2.0

        for item in text_items:
            if not isinstance(item, dict):
                continue
            text_str = str(item.get('text') or item.get('userText') or '').strip()
            if not text_str:
                continue

            font_size = float(item.get('fontSize', 48)) * avg_scale
            font_family = item.get('fontFamily', '')
            font = _load_font(font_family, font_size)

            top = float(item.get('top', 0)) * scale_y
            left = float(item.get('left', 0)) * scale_x

            color_spec = item.get('color', '#ffffff')
            fill_color = _parse_color(color_spec)

            align = str(item.get('textAlign') or item.get('align') or 'center').lower()
            if align not in ['center', 'left', 'right']:
                align = 'center'

            # Text wrapping: limit width to canvas margins
            max_line_width = int(canvas_width * 0.88)
            wrapped_text = _wrap_text_to_width(text_str, font, max_line_width, draw)

            # Pillow text anchor
            # When aligned center: 'ma' (middle-ascender) horizontally centers at 'left'
            if align == 'center':
                anchor = 'ma'
            elif align == 'right':
                anchor = 'ra'
            else:
                anchor = 'la'

            # 1. Subtle drop-shadow for high contrast against diverse scenes
            shadow_offset = max(2, int(3 * avg_scale))
            shadow_color = (0, 0, 0, 160)
            draw.multiline_text(
                (left + shadow_offset, top + shadow_offset),
                wrapped_text,
                font=font,
                fill=shadow_color,
                align=align,
                anchor=anchor
            )

            # 2. Main crisp typography
            draw.multiline_text(
                (left, top),
                wrapped_text,
                font=font,
                fill=fill_color,
                align=align,
                anchor=anchor
            )

        return overlay

    @classmethod
    def render_face_cutout_overlay(cls, clip_data, bride_face_url=None, groom_face_url=None, canvas_width=1080, canvas_height=1920):
        """
        Loads circular face cutout PNGs and composites them at coordinates specified
        in characterList (left, top, width, height, rotate).
        """
        overlay = Image.new('RGBA', (canvas_width, canvas_height), (0, 0, 0, 0))

        scale_x = canvas_width / 1080.0
        scale_y = canvas_height / 1920.0

        characters = []
        if isinstance(clip_data, dict):
            if 'characterList' in clip_data and isinstance(clip_data['characterList'], list):
                characters = clip_data['characterList']
            elif 'characters' in clip_data and isinstance(clip_data['characters'], list):
                characters = clip_data['characters']

        # If no explicit characters provided, but face URLs are present, use default couple positions
        is_swapped = False
        if isinstance(clip_data, dict):
            is_swapped = bool(clip_data.get('faces_swapped', False) or clip_data.get('is_swapped', False))

        if not characters:
            b_left = 334
            g_left = 641
            b_top = 648
            g_top = 616
            if bride_face_url and groom_face_url:
                characters = [
                    {'role': 'bride', 'left': b_left, 'top': b_top, 'width': 175, 'height': 185, 'rotate': 0, 'face_url': bride_face_url},
                    {'role': 'groom', 'left': g_left, 'top': g_top, 'width': 185, 'height': 185, 'rotate': 0, 'face_url': groom_face_url},
                ]
            elif bride_face_url:
                characters = [
                    {'role': 'bride', 'left': b_left, 'top': b_top, 'width': 175, 'height': 185, 'rotate': 0, 'face_url': bride_face_url}
                ]
            elif groom_face_url:
                characters = [
                    {'role': 'groom', 'left': g_left, 'top': g_top, 'width': 185, 'height': 185, 'rotate': 0, 'face_url': groom_face_url}
                ]

        for char in characters:
            if not isinstance(char, dict):
                continue

            role = str(char.get('role', 'couple')).lower()
            face_source = char.get('face_url')
            if not face_source:
                if 'bride' in role:
                    face_source = bride_face_url
                elif 'groom' in role:
                    face_source = groom_face_url
                else:
                    face_source = bride_face_url or groom_face_url

            if not face_source:
                continue

            face_img = _load_image_from_source(face_source)
            if not face_img:
                continue

            # Crop square aspect ratio for proportional face mask
            face_img_rgba = face_img.convert('RGBA')
            min_dim = min(face_img_rgba.width, face_img_rgba.height)
            crop_x = (face_img_rgba.width - min_dim) // 2
            crop_y = (face_img_rgba.height - min_dim) // 2
            face_square = face_img_rgba.crop((crop_x, crop_y, crop_x + min_dim, crop_y + min_dim))

            # Target dimensions
            target_w = max(10, int(float(char.get('width', 185)) * scale_x))
            target_h = max(10, int(float(char.get('height', 215)) * scale_y))
            face_resized = face_square.resize((target_w, target_h), Image.Resampling.LANCZOS)

            # Soft-feathered elliptical alpha mask with Gaussian edge blur
            mask = Image.new('L', (target_w, target_h), 0)
            mask_draw = ImageDraw.Draw(mask)
            pad_x = max(6, int(target_w * 0.05))
            pad_y = max(6, int(target_h * 0.05))
            mask_draw.ellipse((pad_x, pad_y, target_w - pad_x, target_h - pad_y), fill=255)
            mask = mask.filter(ImageFilter.GaussianBlur(radius=8))
            r, g, b, orig_a = face_resized.split()
            face_resized.putalpha(ImageChops.multiply(orig_a, mask))

            # Rotation
            rotate_deg = float(char.get('rotate', 0))
            if rotate_deg != 0:
                face_resized = face_resized.rotate(rotate_deg, expand=True, resample=Image.Resampling.BICUBIC)

            # Position - Auto-correct legacy coordinates to calibrated head level
            raw_top = float(char.get('top', 648 if 'bride' in role else 616))
            if raw_top in (720, 310, 275, 635):
                raw_top = 648 if 'bride' in role else 616
            raw_left = float(char.get('left', 0))
            if (raw_left in (560, 615, 595)) and 'groom' in role:
                raw_left = 641
            elif (raw_left in (340, 345)) and 'bride' in role:
                raw_left = 334

            pos_x = int(raw_left * scale_x)
            pos_y = int(raw_top * scale_y)

            overlay.paste(face_resized, (pos_x, pos_y), face_resized)

        return overlay

    @classmethod
    def _apply_camera_orbit(cls, bg_image, scale=1.0, dx=0.0, dy=0.0, target_w=1080, target_h=1920):
        """
        Applies subtle 2.5D orbital camera motion (Ken Burns zoom & pan) to make
        background scenes revolve and feel cinematic behind the couple.
        """
        if abs(scale - 1.0) < 0.005 and abs(dx) < 0.5 and abs(dy) < 0.5:
            return bg_image.copy()

        # Base overscan margin ensures horizontal pan never gets clipped at scale=1.0
        base_overscan = 1.05
        effective_scale = max(1.0, float(scale)) * base_overscan
        new_w = max(target_w, int(round(target_w * effective_scale)))
        new_h = max(target_h, int(round(target_h * effective_scale)))

        scaled_bg = bg_image.resize((new_w, new_h), Image.Resampling.BILINEAR)

        max_pan_x = new_w - target_w
        max_pan_y = new_h - target_h

        cx = int(round((max_pan_x / 2.0) + dx))
        cy = int(round((max_pan_y / 2.0) + dy))

        cx = max(0, min(max_pan_x, cx))
        cy = max(0, min(max_pan_y, cy))

        return scaled_bg.crop((cx, cy, cx + target_w, cy + target_h))

    @classmethod
    def apply_watermark(cls, image, watermark_text="Arts By Graphic Preview"):
        """
        Adds a semi-transparent diagonal watermark across the canvas if is_watermarked is True.
        """
        was_rgb = (image.mode == 'RGB')
        base = image.convert('RGBA')
        width, height = base.size

        wm_layer = Image.new('RGBA', (width, height), (0, 0, 0, 0))
        wm_draw = ImageDraw.Draw(wm_layer)

        font_size = max(28, int(width * 0.048))
        font = _load_font('Georgia', font_size)

        bbox = font.getbbox(watermark_text)
        tw = max(10, bbox[2] - bbox[0] + 40)
        th = max(10, bbox[3] - bbox[1] + 20)

        stamp = Image.new('RGBA', (tw, th), (0, 0, 0, 0))
        stamp_draw = ImageDraw.Draw(stamp)
        stamp_draw.text((12, 6), watermark_text, font=font, fill=(0, 0, 0, 90))
        stamp_draw.text((10, 4), watermark_text, font=font, fill=(255, 255, 255, 95))

        rotated_stamp = stamp.rotate(32, expand=True, resample=Image.Resampling.BICUBIC)
        rw, rh = rotated_stamp.size

        step_x = max(rw, int(width * 0.6))
        step_y = max(rh, int(height * 0.28))
        for y in range(int(height * 0.08), int(height * 0.92), step_y):
            offset_x = (y // step_y) % 2 * (step_x // 2)
            for x in range(-rw // 2 + offset_x, width + rw, step_x):
                wm_layer.paste(rotated_stamp, (x, y), rotated_stamp)

        # Bottom preview ribbon
        ribbon_h = max(30, int(height * 0.035))
        ribbon_y = height - ribbon_h - 36
        wm_draw.rectangle([40, ribbon_y, width - 40, ribbon_y + ribbon_h], fill=(15, 15, 20, 160))
        ribbon_font = _load_font('Arial', int(ribbon_h * 0.42))
        ribbon_text = f"★ {watermark_text.upper()} ★ PREVIEW COPY ★"
        wm_draw.text(
            (width // 2, ribbon_y + ribbon_h // 2),
            ribbon_text,
            font=ribbon_font,
            fill=(255, 218, 120, 220),
            anchor='mm'
        )

        composited = Image.alpha_composite(base, wm_layer)
        return composited.convert('RGB') if was_rgb else composited

    @classmethod
    def _create_fallback_background(cls, width=1080, height=1920):
        """
        Synthesizes a royal luxury wedding gradient background with gold ornamental borders.
        """
        bg = Image.new('RGBA', (width, height), (16, 18, 28, 255))
        draw = ImageDraw.Draw(bg)

        # Elegant vertical gradient
        for y in range(height):
            ratio = y / float(height)
            r = int(14 + 12 * ratio)
            g = int(18 + 14 * ratio)
            b = int(32 + 30 * ratio)
            draw.line([(0, y), (width, y)], fill=(r, g, b, 255))

        # Gold royal border frames
        gold_color = (212, 175, 55, 190)
        gold_inner = (212, 175, 55, 110)
        inset = 38
        draw.rectangle([inset, inset, width - inset, height - inset], outline=gold_color, width=3)
        draw.rectangle([inset + 14, inset + 14, width - inset - 14, height - inset - 14], outline=gold_inner, width=1)

        return bg

    @classmethod
    def _get_clip_background(cls, clip_data, project, width=1080, height=1920):
        """
        Loads, aspect-ratio crops, and scales the background scene for a clip.
        """
        bg = None
        img_source = None
        if isinstance(clip_data, dict):
            img_source = clip_data.get('image') or clip_data.get('backgroundImage')

        if not img_source and hasattr(project, 'template') and project.template:
            img_source = project.template.preview_url

        if img_source:
            loaded = _load_image_from_source(img_source)
            if loaded:
                bg_w, bg_h = loaded.size
                target_ratio = width / float(height)
                src_ratio = bg_w / float(bg_h)
                if src_ratio > target_ratio:
                    new_w = int(bg_h * target_ratio)
                    crop_x = (bg_w - new_w) // 2
                    cropped = loaded.crop((crop_x, 0, crop_x + new_w, bg_h))
                else:
                    new_h = int(bg_w / target_ratio)
                    crop_y = (bg_h - new_h) // 2
                    cropped = loaded.crop((0, crop_y, bg_w, crop_y + new_h))
                bg = cropped.resize((width, height), Image.Resampling.LANCZOS).convert('RGBA')

        if bg is None:
            bg = cls._create_fallback_background(width, height)
        return bg

    @staticmethod
    def _clip_has_characters(clip_data):
        """Returns whether a scene clip should render animated couple characters."""
        if not isinstance(clip_data, dict):
            return False
        if clip_data.get('has_characters') is False:
            return False
        clip_chars = clip_data.get('characters') or clip_data.get('characterList')
        return (clip_chars is not None and len(clip_chars) > 0) or bool(
            clip_data.get('inject_characters')
            or clip_data.get('inject_body')
            or clip_data.get('has_characters')
            or clip_data.get('caricature')
        )

    @classmethod
    def render_scene_composite(cls, clip_data, project, is_watermarked=True):
        """
        Combines background scene frame + text overlay + face cutout overlay + watermark
        into a master 1080x1920 composite image.
        """
        width, height = 1080, 1920
        bg = cls._get_clip_background(clip_data, project, width, height)

        # 1.5 Couple body injection for empty backgrounds or caricature scenes
        from .character_library import CharacterLibrary
        img_source = clip_data.get('image') or clip_data.get('backgroundImage')
        if not img_source and hasattr(project, 'template') and project.template:
            img_source = project.template.preview_url

        # 2. Bride & Groom face cutouts
        bride_url = getattr(project, 'bride_face_url', '')
        groom_url = getattr(project, 'groom_face_url', '')
        face_slots = getattr(project, 'face_slots', None)
        if not bride_url and isinstance(face_slots, dict):
            bride_url = face_slots.get('bride', {}).get('cutout_url') or face_slots.get('bride', {}).get('url')
        if not groom_url and isinstance(face_slots, dict):
            groom_url = face_slots.get('groom', {}).get('cutout_url') or face_slots.get('groom', {}).get('url')

        if isinstance(clip_data, dict) and 'characterList' in clip_data:
            for c in clip_data['characterList']:
                if isinstance(c, dict):
                    r = str(c.get('role', '')).lower()
                    u = c.get('face_url')
                    if u and 'bride' in r and not bride_url:
                        bride_url = u
                    elif u and 'groom' in r and not groom_url:
                        groom_url = u

        clip_has_characters = cls._clip_has_characters(clip_data)
        needs_body = CharacterLibrary.is_empty_background(img_source, clip_data) and clip_has_characters
        has_faces = bool((bride_url or groom_url) and (clip_has_characters or not CharacterLibrary.is_empty_background(img_source, clip_data)))

        if needs_body:
            body_img = CharacterLibrary.get_body_image(canvas_width=width, canvas_height=height)
            if body_img:
                bg = Image.alpha_composite(bg, body_img)

        if has_faces:
            from .face_swapper import FaceSwapService
            try:
                bg = FaceSwapService.swap_faces_on_canvas(bg, bride_source=bride_url, groom_source=groom_url)
            except Exception as e:
                logger.warning(f"FaceSwapService fallback in render_scene_composite: {e}")
                face_overlay = cls.render_face_cutout_overlay(clip_data, bride_url, groom_url, width, height)
                bg = Image.alpha_composite(bg, face_overlay)
        composite = bg

        # 3. Dynamic scene typography
        text_overlay = cls.render_text_overlay(clip_data, width, height)
        composite = Image.alpha_composite(composite, text_overlay)

        # 4. Watermark
        if is_watermarked:
            composite = cls.apply_watermark(composite, "Arts By Graphic Preview")

        return composite.convert('RGB')

    @classmethod
    def render_animated_scene_frames(cls, clip_data, project, is_watermarked=True, fps=6):
        """
        Renders an animated sequence of 1080x1920 frames for a scene clip:
        - Resolves AI event choreography (or user preset override).
        - Generates dynamic character body animation (swaying, dance bounce, varmala lean).
        - Generates celebration particle overlays (rose petals, marigolds, golden confetti).
        - Blends with background and text overlay.
        """
        width, height = 1080, 1920
        duration = max(1, int(clip_data.get('clipDuration', 3)))
        total_frames = max(2, duration * fps)

        # 1. Base background scene
        bg = cls._get_clip_background(clip_data, project, width, height)

        # 2. Dynamic Scene Typography
        text_overlay = cls.render_text_overlay(clip_data, width, height)

        # 3. Resolve Choreography & Particle Presets
        clip_name = clip_data.get('name') or clip_data.get('title') or ''
        choreography = AIEventChoreographer.choreograph_scene(clip_name, scene_title=project.title)

        motion_preset = clip_data.get('motionPreset') or clip_data.get('characterMotion') or choreography.get('motion_preset', 'gentle_sway')
        if motion_preset == 'auto':
            motion_preset = choreography.get('motion_preset', 'gentle_sway')

        particle_preset = clip_data.get('particlePreset') or clip_data.get('particleEffect') or choreography.get('particle_preset', 'rose_petals')
        if particle_preset == 'auto':
            particle_preset = choreography.get('particle_preset', 'rose_petals')

        # 4. Resolve Bride & Groom Face Cutouts & Anchors
        bride_url = getattr(project, 'bride_face_url', '')
        groom_url = getattr(project, 'groom_face_url', '')
        face_slots = getattr(project, 'face_slots', None)
        if not bride_url and isinstance(face_slots, dict):
            bride_url = face_slots.get('bride', {}).get('cutout_url') or face_slots.get('bride', {}).get('url')
        if not groom_url and isinstance(face_slots, dict):
            groom_url = face_slots.get('groom', {}).get('cutout_url') or face_slots.get('groom', {}).get('url')

        # Resolve character anchors from clip_data
        bride_anchor = None
        groom_anchor = None
        char_list = clip_data.get('characterList', []) if isinstance(clip_data, dict) else []
        for c_entry in char_list:
            if not isinstance(c_entry, dict):
                continue
            role = str(c_entry.get('role', '')).lower()
            top_val = float(c_entry.get('top', 635))
            if top_val in (720, 310, 275):
                top_val = 635
            left_val = float(c_entry.get('left', 340 if 'bride' in role else 595))
            if left_val in (560, 615) and 'groom' in role:
                left_val = 595
            elif left_val in (340, 345) and 'bride' in role:
                left_val = 340
            anchor_dict = {
                'left': left_val,
                'top': top_val,
                'width': float(c_entry.get('width', 175 if 'bride' in role else 185)),
                'height': float(c_entry.get('height', 185)),
                'rotate': float(c_entry.get('rotate', 0)),
            }
            if 'bride' in role:
                bride_anchor = anchor_dict
            elif 'groom' in role:
                groom_anchor = anchor_dict

        # 5. Generate Animated Frame Sequence with 2.5D Camera Orbit
        from .character_library import CharacterLibrary
        img_source = clip_data.get('image') or clip_data.get('backgroundImage')
        if not img_source and hasattr(project, 'template') and project.template:
            img_source = project.template.preview_url

        clip_has_characters = cls._clip_has_characters(clip_data)
        needs_body = CharacterLibrary.is_empty_background(img_source, clip_data) and clip_has_characters
        has_faces = bool((bride_url or groom_url) and (clip_has_characters or not CharacterLibrary.is_empty_background(img_source, clip_data)))
        body_asset = CharacterLibrary.get_body_image(canvas_width=width, canvas_height=height) if needs_body else None

        # Pre-swap faces with landmark alignment & Lab color grading
        if has_faces:
            from .face_swapper import FaceSwapService
            try:
                if needs_body and body_asset is not None:
                    body_asset = FaceSwapService.swap_faces_on_canvas(body_asset, bride_source=bride_url, groom_source=groom_url)
                else:
                    bg = FaceSwapService.swap_faces_on_canvas(bg, bride_source=bride_url, groom_source=groom_url)
            except Exception as e:
                logger.warning(f"FaceSwapService error in render_animated_scene_frames: {e}")

        frames = []
        for f_idx in range(total_frames):
            # 2.5D Background Camera Orbit (Revolving / Ken Burns motion: zoom 1.0 -> 1.04 & horizontal revolving pan)
            progress = f_idx / max(1, total_frames - 1)
            orbit_scale = 1.0 + (0.04 * progress)
            orbit_dx = (progress - 0.5) * 24.0
            orbit_dy = math.sin(progress * math.pi) * 8.0
            frame = cls._apply_camera_orbit(bg, orbit_scale, orbit_dx, orbit_dy, width, height)

            # Character Motion Layer (if injected body is present, animate docked body)
            if needs_body and body_asset is not None:
                char_frame = CharacterMotionEngine.generate_character_frame(
                    bride_cutout=None,
                    groom_cutout=None,
                    frame_idx=f_idx,
                    total_frames=total_frames,
                    fps=fps,
                    motion_preset=motion_preset,
                    canvas_width=width,
                    canvas_height=height,
                    bride_anchor=bride_anchor,
                    groom_anchor=groom_anchor,
                    body_image=body_asset,
                )
                if char_frame:
                    frame = Image.alpha_composite(frame, char_frame)
            elif not has_faces:
                # Fallback for manual character cutouts without pre-swapped face
                char_frame = CharacterMotionEngine.generate_character_frame(
                    bride_cutout=bride_url,
                    groom_cutout=groom_url,
                    frame_idx=f_idx,
                    total_frames=total_frames,
                    fps=fps,
                    motion_preset=motion_preset,
                    canvas_width=width,
                    canvas_height=height,
                    bride_anchor=bride_anchor,
                    groom_anchor=groom_anchor,
                    body_image=body_asset,
                )
                if char_frame:
                    frame = Image.alpha_composite(frame, char_frame)

            # Festive Particle Dynamics Layer
            if particle_preset and particle_preset != 'none':
                particle_frame = ParticleDynamicsEngine.generate_particle_frame(
                    particle_preset=particle_preset,
                    frame_idx=f_idx,
                    total_frames=total_frames,
                    fps=fps,
                    canvas_width=width,
                    canvas_height=height
                )
                if particle_frame:
                    frame = Image.alpha_composite(frame, particle_frame)

            # Dynamic Text Typography Layer
            if text_overlay:
                frame = Image.alpha_composite(frame, text_overlay)

            # Watermark if draft
            if is_watermarked:
                frame = cls.apply_watermark(frame, "Arts By Graphic Preview")

            frames.append(frame.convert('RGB'))

        return frames

    @classmethod
    def render_fast_preview(
        cls,
        project_id: int,
        scene_index: int = 0,
        width: int = 540,
        height: int = 960,
        is_watermarked: bool = True,
        animated: bool = False
    ):
        """
        Generates a lightweight, single-frame composite (or 2-second animated WebP)
        of the current project scene in < 250ms.
        Returns: (image_bytes, mime_type)
        """
        from digital_videos.models import VideoProject
        from .character_library import CharacterLibrary

        project = VideoProject.objects.select_related('template', 'user').get(pk=project_id)
        clips = project.custom_clips_data
        if not clips and project.template and project.template.raw_json:
            clips = project.template.raw_json.get('clips', [])
        if not clips:
            clips = [{}]

        scene_index = max(0, min(int(scene_index), len(clips) - 1))
        clip_data = clips[scene_index]

        # 1. Base background scene
        bg = cls._get_clip_background(clip_data, project, width, height)

        # 2. Bride & Groom face cutouts and anchors
        bride_url = project.bride_face_url or ''
        groom_url = project.groom_face_url or ''

        img_source = clip_data.get('image') or clip_data.get('backgroundImage')
        if not img_source and hasattr(project, 'template') and project.template:
            img_source = project.template.preview_url

        clip_has_characters = cls._clip_has_characters(clip_data)
        needs_body = CharacterLibrary.is_empty_background(img_source, clip_data) and clip_has_characters
        has_faces = bool((bride_url or groom_url) and (clip_has_characters or not CharacterLibrary.is_empty_background(img_source, clip_data)))
        body_asset = CharacterLibrary.get_body_image(canvas_width=width, canvas_height=height) if needs_body else None

        # 3. Dynamic Scene Typography overlay
        text_overlay = cls.render_text_overlay(clip_data, width, height)

        watermark_needed = is_watermarked and project.is_watermarked
        if project.user and (project.user.username == 'skcards123' or project.user.is_staff or project.user.is_superuser):
            watermark_needed = False

        if animated:
            # Generate 4-frame lightweight animated WebP (~1.5s preview loop)
            total_frames = 5
            fps = 4
            motion_preset = clip_data.get('motionPreset') or 'gentle_sway'
            if motion_preset == 'auto':
                motion_preset = 'gentle_sway'
            particle_preset = clip_data.get('particlePreset') or 'rose_petals'
            if particle_preset == 'auto':
                particle_preset = 'rose_petals'

            if has_faces:
                from .face_swapper import FaceSwapService
                try:
                    if body_asset is not None:
                        body_asset = FaceSwapService.swap_faces_on_canvas(body_asset, bride_source=bride_url, groom_source=groom_url)
                    else:
                        bg = FaceSwapService.swap_faces_on_canvas(bg, bride_source=bride_url, groom_source=groom_url)
                except Exception as e:
                    logger.warning(f"FaceSwapService fallback in animated fast preview: {e}")

            frames = []
            for f_idx in range(total_frames):
                progress = f_idx / max(1, total_frames - 1)
                orbit_scale = 1.0 + (0.025 * math.sin(progress * math.pi))
                orbit_dx = math.sin(progress * math.pi) * 8.0
                frame = cls._apply_camera_orbit(bg, orbit_scale, orbit_dx, 0.0, width, height)

                if body_asset is not None:
                    char_frame = CharacterMotionEngine.generate_character_frame(
                        bride_cutout=None,
                        groom_cutout=None,
                        frame_idx=f_idx,
                        total_frames=total_frames,
                        fps=fps,
                        motion_preset=motion_preset,
                        canvas_width=width,
                        canvas_height=height,
                        body_image=body_asset,
                    )
                    if char_frame:
                        frame = Image.alpha_composite(frame, char_frame)

                if particle_preset and particle_preset != 'none':
                    p_frame = ParticleDynamicsEngine.generate_particle_frame(
                        particle_preset=particle_preset,
                        frame_idx=f_idx,
                        total_frames=total_frames,
                        fps=fps,
                        canvas_width=width,
                        canvas_height=height
                    )
                    if p_frame:
                        frame = Image.alpha_composite(frame, p_frame)

                if text_overlay:
                    frame = Image.alpha_composite(frame, text_overlay)

                if watermark_needed:
                    frame = cls.apply_watermark(frame, "Arts By Graphic Preview")

                frames.append(frame.convert('RGB'))

            buf = io.BytesIO()
            frames[0].save(
                buf,
                format='WEBP',
                save_all=True,
                append_images=frames[1:],
                duration=350,
                loop=0,
                quality=75
            )
            return buf.getvalue(), 'image/webp'

        # Single frame high-speed preview (< 250ms)
        composite = bg
        if body_asset is not None:
            composite = Image.alpha_composite(composite, body_asset)

        if has_faces:
            from .face_swapper import FaceSwapService
            try:
                composite = FaceSwapService.swap_faces_on_canvas(composite, bride_source=bride_url, groom_source=groom_url)
            except Exception as e:
                logger.warning(f"FaceSwapService fallback in fast preview: {e}")
                face_overlay = cls.render_face_cutout_overlay(clip_data, bride_url, groom_url, width, height)
                composite = Image.alpha_composite(composite, face_overlay)

        if text_overlay:
            composite = Image.alpha_composite(composite, text_overlay)

        if watermark_needed:
            composite = cls.apply_watermark(composite, "Arts By Graphic Preview")

        buf = io.BytesIO()
        composite.convert('RGB').save(buf, format='JPEG', quality=84)
        return buf.getvalue(), 'image/jpeg'

    @classmethod
    def _assemble_video(cls, frame_images, output_mp4_path, fps=2):
        """
        Dual-engine video assembler:
        a) Uses FFmpeg if available to burn overlay PNGs into vertical MP4.
        b) Fallback pure-Python video container assembler that outputs an actual
           ISO MP4 media file to output_mp4_path.
        """
        os.makedirs(os.path.dirname(os.path.abspath(output_mp4_path)), exist_ok=True)
        ffmpeg_bin = shutil.which('ffmpeg')

        if ffmpeg_bin:
            temp_dir = tempfile.mkdtemp(prefix='wedding_card_render_')
            try:
                for idx, frame in enumerate(frame_images):
                    fn = os.path.join(temp_dir, f"frame_{idx:05d}.png")
                    frame.save(fn, format='PNG')

                cmd = [
                    ffmpeg_bin,
                    '-y',
                    '-framerate', str(fps),
                    '-i', os.path.join(temp_dir, 'frame_%05d.png'),
                    '-c:v', 'libx264',
                    '-pix_fmt', 'yuv420p',
                    '-vf', 'scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2',
                    '-movflags', '+faststart',
                    output_mp4_path,
                ]
                res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=45)
                if res.returncode == 0 and os.path.exists(output_mp4_path) and os.path.getsize(output_mp4_path) > 0:
                    return output_mp4_path
            except Exception as e:
                logger.warning(f"FFmpeg execution failed, falling back to pure-Python engine: {e}")
            finally:
                shutil.rmtree(temp_dir, ignore_errors=True)

        # Pure-Python fallback assembler
        jpeg_frames = []
        for frame in frame_images:
            buf = io.BytesIO()
            frame.convert('RGB').save(buf, format='JPEG', quality=88)
            jpeg_frames.append(buf.getvalue())

        _write_iso_mp4_container(output_mp4_path, jpeg_frames, width=1080, height=1920, fps=fps)
        return output_mp4_path

    @classmethod
    def render_project(cls, project_id, order_type='draft'):
        """
        Synchronous render pipeline execution:
        - Loads VideoProject, transitions status to 'processing'.
        - Emits stages: compositing_text -> rendering_frames -> finalizing -> completed.
        - Generates composite scene frames.
        - Assembles output into actual MP4 stored at media/rendered_videos/project_{id}.mp4.
        - Updates project status and rendered_video_url.
        """
        from digital_videos.models import VideoProject

        try:
            project = VideoProject.objects.get(pk=project_id)
        except VideoProject.DoesNotExist:
            logger.error(f"VideoProject {project_id} not found.")
            return None

        is_watermarked = (order_type == 'draft')
        if project.user and (project.user.username == 'skcards123' or project.user.is_staff or project.user.is_superuser):
            is_watermarked = False

        # Stage 1: Compositing text & preparing scenes
        cls.set_project_progress(project.pk, 15, 'compositing_text', 'processing')
        project.status = 'processing'
        project.is_watermarked = is_watermarked
        project.render_stage = 'compositing_text'
        project.render_progress = 15
        project.save()

        try:
            # Determine clips sequence
            clips = []
            if project.custom_clips_data and isinstance(project.custom_clips_data, list):
                clips = project.custom_clips_data
            elif project.template and project.template.raw_json and 'clips' in project.template.raw_json:
                clips = project.template.raw_json.get('clips', [])

            if not clips:
                # Default wedding scene
                title = project.title
                couple = f"{project.bride_name} & {project.groom_name}" if (project.bride_name and project.groom_name) else title
                clips = [
                    {
                        'name': 'Wedding Scene',
                        'clipDuration': 4,
                        'textList': [
                            {'text': couple, 'top': 920, 'left': 540, 'fontSize': 64, 'color': '#d4af37', 'textAlign': 'center'},
                            {'text': project.wedding_date or 'Save The Date', 'top': 1080, 'left': 540, 'fontSize': 42, 'color': '#ffffff', 'textAlign': 'center'},
                            {'text': project.venue or 'Grand Palace Celebration', 'top': 1190, 'left': 540, 'fontSize': 36, 'color': '#cccccc', 'textAlign': 'center'},
                        ]
                    }
                ]

            # Stage 2: Rendering frames
            cls.set_project_progress(project.pk, 35, 'rendering_frames', 'processing')
            project.render_stage = 'rendering_frames'
            project.render_progress = 35
            project.save(update_fields=['render_stage', 'render_progress'])

            frame_images = []
            total_clips = len(clips)
            render_fps = 6
            for idx, clip in enumerate(clips):
                animated_frames = cls.render_animated_scene_frames(
                    clip, project, is_watermarked=is_watermarked, fps=render_fps
                )
                frame_images.extend(animated_frames)

                pct = 35 + int(((idx + 1) / total_clips) * 40)
                cls.set_project_progress(project.pk, min(75, pct), 'rendering_frames', 'processing')

            # Stage 3: Finalizing & assembling video
            cls.set_project_progress(project.pk, 80, 'finalizing', 'processing')
            project.render_stage = 'finalizing'
            project.render_progress = 80
            project.save(update_fields=['render_stage', 'render_progress'])

            output_rel = f"rendered_videos/project_{project.pk}.mp4"
            output_abs = os.path.join(settings.MEDIA_ROOT, 'rendered_videos', f"project_{project.pk}.mp4")

            cls._assemble_video(frame_images, output_abs, fps=render_fps)

            # Stage 4: Completed
            video_url = f"/media/{output_rel}"
            project.rendered_video_url = video_url
            project.status = 'completed'
            project.render_stage = 'completed'
            project.render_progress = 100
            project.save(update_fields=['rendered_video_url', 'status', 'render_stage', 'render_progress'])

            cls.set_project_progress(project.pk, 100, 'completed', 'completed', video_url=video_url)
            return output_abs

        except Exception as err:
            logger.exception(f"Error rendering video project #{project_id}: {err}")
            project.status = 'failed'
            project.render_stage = 'failed'
            project.save(update_fields=['status', 'render_stage'])
            cls.set_project_progress(project.pk, 0, 'failed', 'failed')
            raise

    @classmethod
    def render_project_async(cls, project_id, order_type='draft'):
        """
        Dispatches render_project via ThreadPool background worker so the web
        request returns immediately while video compositing runs asynchronously.
        """
        def _task():
            close_old_connections()
            try:
                return cls.render_project(project_id, order_type)
            finally:
                close_old_connections()

        return cls._executor.submit(_task)
