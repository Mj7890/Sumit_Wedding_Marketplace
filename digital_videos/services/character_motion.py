"""
Procedural Animated Couple Character Motion Engine for Arts By Graphic.

Generates frame-by-frame procedural body motion (sway, dance bounce, inward tilt,
micro-bow, and seated posture) for Bride & Groom cutouts on vertical 9:16 canvases (1080x1920).
All transforms are computed locally using Pillow with zero external API costs.
"""

import os
import io
import math
import base64
import logging
from typing import Optional, Union, Dict, Any, Tuple
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps, ImageFilter, ImageChops

try:
    from django.conf import settings
except ImportError:
    settings = None

logger = logging.getLogger(__name__)


class CharacterMotionEngine:
    """
    Procedural 2D motion engine that brings Bride and Groom cutouts to life
    across different Indian wedding ceremonial events (Sangeet, Varmala, Haldi, etc.).
    """

    DEFAULT_CANVAS_WIDTH = 1080
    DEFAULT_CANVAS_HEIGHT = 1920

    # Default couple anchors (1080x1920 reference coordinate space)
    # Calibrated to caricature head positions (Bride left/mid, Groom right/mid)
    DEFAULT_BRIDE_ANCHOR = {
        'left': 334,
        'top': 648,
        'width': 175,
        'height': 185,
    }
    DEFAULT_GROOM_ANCHOR = {
        'left': 641,
        'top': 616,
        'width': 185,
        'height': 185,
    }

    # Supported motion presets
    PRESETS = {
        'gentle_sway': {
            'description': 'Sinusoidal vertical breathing and gentle natural head tilt',
            'tempo_hz': 0.5,
            'bounce_amplitude': 4.0,
            'tilt_amplitude': 2.5,
        },
        'sangeet_bounce': {
            'description': 'Rhythmic dance bounce with joyful sway and squash/stretch',
            'tempo_hz': 1.8,
            'bounce_amplitude': 12.0,
            'tilt_amplitude': 4.0,
        },
        'varmala_lean': {
            'description': 'Bride and Groom tenderly leaning inward toward each other',
            'tempo_hz': 0.45,
            'bounce_amplitude': 3.5,
            'tilt_amplitude': 3.5,
        },
        'royal_namaste': {
            'description': 'Respectful dignified micro-bow with subtle scale zoom',
            'tempo_hz': 0.35,
            'bounce_amplitude': 6.0,
            'tilt_amplitude': 1.8,
        },
        'seated_haldi': {
            'description': 'Seated low-profile posture with shoulder sway and head tilt',
            'tempo_hz': 0.8,
            'bounce_amplitude': 3.0,
            'tilt_amplitude': 2.5,
        },
    }

    PRESET_ALIASES = {
        'sway': 'gentle_sway',
        'breathing': 'gentle_sway',
        'default': 'gentle_sway',
        'ganesh': 'gentle_sway',
        'ganesh_vandana': 'gentle_sway',
        'mehendi': 'gentle_sway',
        'mehendi_sway': 'gentle_sway',
        'sangeet': 'sangeet_bounce',
        'dance': 'sangeet_bounce',
        'bounce': 'sangeet_bounce',
        'varmala': 'varmala_lean',
        'pheras': 'varmala_lean',
        'lean': 'varmala_lean',
        'namaste': 'royal_namaste',
        'royal': 'royal_namaste',
        'reception': 'royal_namaste',
        'haldi': 'seated_haldi',
        'seated': 'seated_haldi',
    }

    # In-memory image cache to avoid redundant disk I/O / decodes across video frames
    _cutout_cache: Dict[str, Image.Image] = {}

    @classmethod
    def list_presets(cls) -> list:
        """Returns list of supported motion preset names."""
        return list(cls.PRESETS.keys())

    @classmethod
    def get_preset_info(cls, preset_name: str) -> Dict[str, Any]:
        """Returns metadata for the requested preset."""
        norm = cls._normalize_preset_name(preset_name)
        return cls.PRESETS.get(norm, cls.PRESETS['gentle_sway']).copy()

    @classmethod
    def clear_cache(cls) -> None:
        """Clears cached cutout images from memory."""
        cls._cutout_cache.clear()

    @classmethod
    def _normalize_preset_name(cls, preset: Optional[str]) -> str:
        """Resolves alias or case differences to a canonical preset name."""
        if not preset:
            return 'gentle_sway'
        key = str(preset).strip().lower().replace('-', '_').replace(' ', '_')
        if key in cls.PRESETS:
            return key
        if key in cls.PRESET_ALIASES:
            return cls.PRESET_ALIASES[key]
        return 'gentle_sway'

    @classmethod
    def _load_cutout(cls, source: Any) -> Optional[Image.Image]:
        """
        Safely loads a cutout image from:
        - PIL.Image.Image
        - Local file path / Path
        - Base64 data URI
        - Media or static relative path
        - HTTP/HTTPS URL
        Returns a 32-bit RGBA PIL Image, or None if invalid.
        """
        if source is None:
            return None

        # 1. Already a PIL Image
        if isinstance(source, Image.Image):
            return source.convert('RGBA')

        source_str = str(source).strip()
        if not source_str:
            return None

        # Check cache
        if source_str in cls._cutout_cache:
            return cls._cutout_cache[source_str].copy()

        # 2. Base64 Data URI
        if source_str.startswith('data:image'):
            try:
                encoded = source_str.split(',', 1)[1] if ',' in source_str else source_str
                data = base64.b64decode(encoded)
                img = Image.open(io.BytesIO(data)).convert('RGBA')
                cls._cutout_cache[source_str] = img
                return img.copy()
            except Exception as e:
                logger.warning(f"[CharacterMotionEngine] Failed decoding base64 image: {e}")
                return None

        # 3. Local filesystem candidates
        local_src = source_str
        if local_src.startswith('http://') or local_src.startswith('https://'):
            if '127.0.0.1' in local_src or 'localhost' in local_src:
                local_src = '/' + '/'.join(local_src.split('/')[3:])

        candidates = [source_str, local_src]
        try:
            if settings and getattr(settings, 'configured', False):
                if hasattr(settings, 'MEDIA_ROOT') and settings.MEDIA_ROOT:
                    clean_rel = local_src.lstrip('/\\').replace('media/', '', 1)
                    candidates.append(os.path.join(settings.MEDIA_ROOT, clean_rel))
                    candidates.append(os.path.join(settings.MEDIA_ROOT, local_src.lstrip('/\\')))
                if hasattr(settings, 'BASE_DIR') and settings.BASE_DIR:
                    candidates.append(os.path.join(settings.BASE_DIR, local_src.lstrip('/\\')))
        except Exception:
            pass

        for path_cand in candidates:
            if os.path.exists(path_cand) and os.path.isfile(path_cand):
                try:
                    img = Image.open(path_cand).convert('RGBA')
                    cls._cutout_cache[source_str] = img
                    return img.copy()
                except Exception as e:
                    logger.warning(f"[CharacterMotionEngine] Failed opening local image {path_cand}: {e}")

        # 4. HTTP / HTTPS URL
        if source_str.startswith('http://') or source_str.startswith('https://'):
            try:
                import requests
                resp = requests.get(source_str, timeout=6)
                if resp.status_code == 200:
                    img = Image.open(io.BytesIO(resp.content)).convert('RGBA')
                    cls._cutout_cache[source_str] = img
                    return img.copy()
            except Exception as e:
                logger.warning(f"[CharacterMotionEngine] Failed fetching remote image {source_str}: {e}")

        return None

    @classmethod
    def _prepare_cutout(cls, img: Image.Image, target_w: int, target_h: int) -> Image.Image:
        """
        Prepares a cutout for composition:
        - If transparent PNG/cutout: scales preserving aspect ratio or fits cleanly.
        - If opaque photo: center-crops square and applies antialiased circular alpha mask.
        """
        if img.mode != 'RGBA':
            img = img.convert('RGBA')

        # Check if image already has transparent background
        alpha = img.getchannel('A')
        extrema = alpha.getextrema()
        has_transparency = extrema and extrema[0] < 240

        target_w = max(10, int(target_w))
        target_h = max(10, int(target_h))

        if has_transparency:
            # Check if this cutout is already contour-cut or square photo with alpha
            # If aspect is close to square (like cropper.js output), apply feathered oval to eliminate harsh square borders
            aspect = img.width / max(1, img.height)
            if 0.8 <= aspect <= 1.25:
                resized = img.resize((target_w, target_h), Image.Resampling.LANCZOS)
                # Apply soft feathered elliptical mask
                mask = Image.new('L', (target_w, target_h), 0)
                mask_draw = ImageDraw.Draw(mask)
                pad_x = max(6, int(target_w * 0.05))
                pad_y = max(6, int(target_h * 0.05))
                mask_draw.ellipse((pad_x, pad_y, target_w - pad_x, target_h - pad_y), fill=255)
                mask = mask.filter(ImageFilter.GaussianBlur(radius=8))
                r, g, b, a = resized.split()
                resized.putalpha(ImageChops.multiply(a, mask))
                return resized
            else:
                # Scale proportionally to fit within target bounding box
                ratio = min(target_w / img.width, target_h / img.height)
                nw = max(1, int(round(img.width * ratio)))
                nh = max(1, int(round(img.height * ratio)))
                scaled = img.resize((nw, nh), Image.Resampling.LANCZOS)
                
                # Center onto target transparent box
                box = Image.new('RGBA', (target_w, target_h), (0, 0, 0, 0))
                ox = (target_w - nw) // 2
                oy = (target_h - nh) // 2
                box.paste(scaled, (ox, oy), scaled)
                return box
        else:
            # Opaque photo: center-crop square and apply antialiased feathered oval mask
            min_dim = min(img.width, img.height)
            cx = (img.width - min_dim) // 2
            cy = (img.height - min_dim) // 2
            square = img.crop((cx, cy, cx + min_dim, cy + min_dim)).convert('RGBA')
            resized = square.resize((target_w, target_h), Image.Resampling.LANCZOS)

            # Feathered oval mask
            mask = Image.new('L', (target_w, target_h), 0)
            mask_draw = ImageDraw.Draw(mask)
            pad_x = max(6, int(target_w * 0.05))
            pad_y = max(6, int(target_h * 0.05))
            mask_draw.ellipse((pad_x, pad_y, target_w - pad_x, target_h - pad_y), fill=255)
            mask = mask.filter(ImageFilter.GaussianBlur(radius=8))
            resized.putalpha(mask)
            return resized

    @classmethod
    def calculate_transforms(
        cls,
        preset: str,
        frame_idx: int,
        total_frames: int,
        fps: float,
        scale_x: float = 1.0,
        scale_y: float = 1.0,
    ) -> Dict[str, Dict[str, float]]:
        """
        Calculates kinematic offsets (dx, dy, rotate, scale_w, scale_h)
        for bride and groom characters at a specific frame timestamp.
        """
        preset_key = cls._normalize_preset_name(preset)
        fps_val = max(1.0, float(fps))
        t = frame_idx / fps_val

        # ----------------------------------------------------
        # 1. GENTLE SWAY (Breathing + Natural Head Tilt)
        # ----------------------------------------------------
        if preset_key == 'gentle_sway':
            f = 0.5  # 0.5 Hz = 2 second full breathing cycle
            omega = 2.0 * math.pi * f
            
            # Sinusoidal vertical breathing (amplitude = 3.5px) synchronized for couple body and docked heads
            body_dy = 3.5 * math.sin(omega * t) * scale_y
            body_dx = 1.5 * math.cos(omega * t) * scale_x
            
            # Natural subtle head tilt (+-2.0 deg)
            tilt_bride = 2.0 * math.sin(omega * t)
            tilt_groom = -2.0 * math.sin(omega * t)
            
            # Breathing chest expansion
            scale_b = 1.0 + 0.012 * math.sin(omega * t)
            
            return {
                'body': {'dx': body_dx, 'dy': body_dy, 'rotate': 0.0, 'scale_w': scale_b, 'scale_h': scale_b},
                'bride': {'dx': body_dx, 'dy': body_dy, 'rotate': tilt_bride, 'scale_w': scale_b, 'scale_h': scale_b},
                'groom': {'dx': body_dx, 'dy': body_dy, 'rotate': tilt_groom, 'scale_w': scale_b, 'scale_h': scale_b},
            }

        # ----------------------------------------------------
        # 2. SANGEET BOUNCE (Dance Bounce, Sway, f=1.8Hz)
        # ----------------------------------------------------
        elif preset_key == 'sangeet_bounce':
            f = 1.8  # 1.8 Hz festive dance beat
            omega = 2.0 * math.pi * f
            
            # Rhythmic dance bounce (amplitude = 10px) synchronized across body and heads
            body_dy = 10.0 * math.sin(omega * t) * scale_y
            body_dx = 2.5 * math.cos(omega * t) * scale_x
            
            # Sway (+-3.5 deg)
            tilt_bride = 3.5 * math.sin(omega * t)
            tilt_groom = -3.5 * math.sin(omega * t)
            
            # Squash and stretch rhythmic pulse
            squash_b = 0.02 * math.sin(omega * t)
            
            return {
                'body': {'dx': body_dx, 'dy': body_dy, 'rotate': 0.0, 'scale_w': 1.0 + squash_b, 'scale_h': 1.0 - squash_b},
                'bride': {'dx': body_dx, 'dy': body_dy, 'rotate': tilt_bride, 'scale_w': 1.0 + squash_b, 'scale_h': 1.0 - squash_b},
                'groom': {'dx': body_dx, 'dy': body_dy, 'rotate': tilt_groom, 'scale_w': 1.0 + squash_b, 'scale_h': 1.0 - squash_b},
            }

        # ----------------------------------------------------
        # 3. VARMALA LEAN (Inward Tilt toward Center +-3.5 deg)
        # ----------------------------------------------------
        elif preset_key == 'varmala_lean':
            f = 0.45  # Slow romantic tempo
            omega = 2.0 * math.pi * f
            
            body_dy = 3.5 * math.sin(omega * t) * scale_y
            body_dx = 1.5 * math.cos(omega * t) * scale_x
            
            # Inward lean: Bride (left) tilts right (+deg), Groom (right) tilts left (-deg)
            tilt_bride = 3.0 * (0.7 + 0.3 * math.sin(omega * t))
            tilt_groom = -3.0 * (0.7 + 0.3 * math.sin(omega * t))
            
            scale_val = 1.0 + 0.01 * math.sin(omega * t)
            return {
                'body': {'dx': body_dx, 'dy': body_dy, 'rotate': 0.0, 'scale_w': scale_val, 'scale_h': scale_val},
                'bride': {'dx': body_dx + (1.5 * scale_x), 'dy': body_dy, 'rotate': tilt_bride, 'scale_w': scale_val, 'scale_h': scale_val},
                'groom': {'dx': body_dx - (1.5 * scale_x), 'dy': body_dy, 'rotate': tilt_groom, 'scale_w': scale_val, 'scale_h': scale_val},
            }

        # ----------------------------------------------------
        # 4. ROYAL NAMASTE (Micro-Bow with Subtle Scale Zoom)
        # ----------------------------------------------------
        elif preset_key == 'royal_namaste':
            f = 0.35  # Dignified royal pace
            omega = 2.0 * math.pi * f
            
            # Smooth respectful micro-bow dip (0 to 6px)
            bow_dip = 6.0 * (0.5 - 0.5 * math.cos(omega * t)) * scale_y
            
            # Respectful slight forward / inward tilt
            tilt_bride = 1.8 * (0.5 - 0.5 * math.cos(omega * t))
            tilt_groom = -1.8 * (0.5 - 0.5 * math.cos(omega * t))
            
            # Subtle scale zoom in and out
            zoom = 1.0 + 0.025 * math.sin(omega * t)
            
            return {
                'body': {'dx': 0.0, 'dy': bow_dip, 'rotate': 0.0, 'scale_w': zoom, 'scale_h': zoom},
                'bride': {'dx': 0.0, 'dy': bow_dip, 'rotate': tilt_bride, 'scale_w': zoom, 'scale_h': zoom},
                'groom': {'dx': 0.0, 'dy': bow_dip, 'rotate': tilt_groom, 'scale_w': zoom, 'scale_h': zoom},
            }

        # ----------------------------------------------------
        # 5. SEATED HALDI (Low-Profile Shoulder Sway & Head Tilt)
        # ----------------------------------------------------
        elif preset_key == 'seated_haldi':
            f = 0.8  # Rhythmic ceremonial sway
            omega = 2.0 * math.pi * f
            
            # Seated posture vertical baseline offset + breathing
            seated_offset = 12.0 * scale_y
            body_dy = seated_offset + 3.0 * math.sin(omega * t) * scale_y
            body_dx = 3.0 * math.sin(omega * t) * scale_x
            
            # Head tilt (+-2.0 deg)
            tilt_bride = 2.0 * math.sin(omega * t)
            tilt_groom = -2.0 * math.sin(omega * t)
            
            return {
                'body': {'dx': body_dx, 'dy': body_dy, 'rotate': 0.0, 'scale_w': 1.0, 'scale_h': 1.0},
                'bride': {'dx': body_dx, 'dy': body_dy, 'rotate': tilt_bride, 'scale_w': 1.0, 'scale_h': 1.0},
                'groom': {'dx': body_dx, 'dy': body_dy, 'rotate': tilt_groom, 'scale_w': 1.0, 'scale_h': 1.0},
            }

        # Fallback to gentle sway
        return cls.calculate_transforms('gentle_sway', frame_idx, total_frames, fps, scale_x, scale_y)

    @classmethod
    def generate_character_frame(
        cls,
        bride_cutout: Any,
        groom_cutout: Any,
        frame_idx: int,
        total_frames: int,
        fps: Union[int, float] = 15,
        motion_preset: str = 'gentle_sway',
        canvas_width: int = 1080,
        canvas_height: int = 1920,
        body_image: Optional[Any] = None,
        **kwargs
    ) -> Image.Image:
        """
        Renders a single 32-bit transparent RGBA frame containing animated Bride and Groom cutouts
        and optional injected character body with synchronized kinematic motion.
        """
        canvas = Image.new('RGBA', (canvas_width, canvas_height), (0, 0, 0, 0))

        # Resolution scaling relative to reference 1080x1920
        scale_x = canvas_width / float(cls.DEFAULT_CANVAS_WIDTH)
        scale_y = canvas_height / float(cls.DEFAULT_CANVAS_HEIGHT)

        # Base anchors
        bride_cfg = kwargs.get('bride_anchor') or cls.DEFAULT_BRIDE_ANCHOR
        groom_cfg = kwargs.get('groom_anchor') or cls.DEFAULT_GROOM_ANCHOR

        b_top = float(bride_cfg.get('top', 648))
        if b_top in (720, 310, 275, 635):
            b_top = 648
        b_left = float(bride_cfg.get('left', 334))
        if b_left in (340, 345):
            b_left = 334
        b_base_left = b_left * scale_x
        b_base_top = b_top * scale_y
        b_base_w = float(bride_cfg.get('width', 175)) * scale_x
        b_base_h = float(bride_cfg.get('height', 185)) * scale_y

        g_top = float(groom_cfg.get('top', 616))
        if g_top in (720, 310, 275, 635):
            g_top = 616
        g_left = float(groom_cfg.get('left', 641))
        if g_left in (560, 615, 595):
            g_left = 641
        g_base_left = g_left * scale_x
        g_base_top = g_top * scale_y
        g_base_w = float(groom_cfg.get('width', 185)) * scale_x
        g_base_h = float(groom_cfg.get('height', 185)) * scale_y

        # Load cutouts
        b_raw = cls._load_cutout(bride_cutout)
        g_raw = cls._load_cutout(groom_cutout)
        body_raw = cls._load_cutout(body_image) if body_image is not None else None

        if b_raw is None and g_raw is None and body_raw is None:
            return canvas

        # Kinematic transforms for this frame
        transforms = cls.calculate_transforms(
            preset=motion_preset,
            frame_idx=frame_idx,
            total_frames=total_frames,
            fps=fps,
            scale_x=scale_x,
            scale_y=scale_y,
        )

        b_tf = transforms.get('bride', {})
        g_tf = transforms.get('groom', {})
        body_tf = transforms.get('body', {})

        # Composite injected character body first with synchronized sway offset
        if body_raw is not None:
            if body_raw.size != (canvas_width, canvas_height):
                body_raw = body_raw.resize((canvas_width, canvas_height), Image.Resampling.LANCZOS)
            body_dx = int(round(body_tf.get('dx', 0.0)))
            body_dy = int(round(body_tf.get('dy', 0.0)))
            canvas.paste(body_raw, (body_dx, body_dy), body_raw)

        # Composite Bride
        if b_raw is not None:
            cls._composite_character(
                canvas=canvas,
                raw_image=b_raw,
                base_left=b_base_left,
                base_top=b_base_top,
                base_w=b_base_w,
                base_h=b_base_h,
                transform=b_tf,
            )

        # Composite Groom
        if g_raw is not None:
            cls._composite_character(
                canvas=canvas,
                raw_image=g_raw,
                base_left=g_base_left,
                base_top=g_base_top,
                base_w=g_base_w,
                base_h=g_base_h,
                transform=g_tf,
            )

        return canvas

    @classmethod
    def _composite_character(
        cls,
        canvas: Image.Image,
        raw_image: Image.Image,
        base_left: float,
        base_top: float,
        base_w: float,
        base_h: float,
        transform: Dict[str, float],
    ) -> None:
        """
        Applies scaling, rotation, and dynamic offset to an individual cutout
        and pastes it onto the canvas using Pillow alpha compositing.
        """
        dx = transform.get('dx', 0.0)
        dy = transform.get('dy', 0.0)
        rotate_deg = transform.get('rotate', 0.0)
        scale_w = max(0.1, transform.get('scale_w', 1.0))
        scale_h = max(0.1, transform.get('scale_h', 1.0))

        # Scaled target dimensions
        target_w = max(4, int(round(base_w * scale_w)))
        target_h = max(4, int(round(base_h * scale_h)))

        # Prepare cutout (antialiased circle or clean transparent cutout)
        prepared = cls._prepare_cutout(raw_image, target_w, target_h)

        # Apply angular rotation with bounding-box expansion to avoid edge clipping
        if abs(rotate_deg) > 0.01:
            prepared = prepared.rotate(
                rotate_deg,
                resample=Image.Resampling.BICUBIC,
                expand=True
            )

        rot_w, rot_h = prepared.size

        # Anchor reference center: (base_left + base_w/2, base_top + base_h/2)
        center_x = base_left + (base_w / 2.0) + dx
        center_y = base_top + (base_h / 2.0) + dy

        # Top-left paste coordinates maintaining center alignment
        paste_x = int(round(center_x - (rot_w / 2.0)))
        paste_y = int(round(center_y - (rot_h / 2.0)))

        # Paste using prepared alpha channel
        canvas.paste(prepared, (paste_x, paste_y), prepared)

    @classmethod
    def generate_sequence(
        cls,
        bride_cutout: Any,
        groom_cutout: Any,
        total_frames: int,
        fps: Union[int, float] = 15,
        motion_preset: str = 'gentle_sway',
        canvas_width: int = 1080,
        canvas_height: int = 1920,
        **kwargs
    ):
        """
        Generator that yields sequential animated transparent frames [0 .. total_frames - 1].
        """
        for idx in range(total_frames):
            yield cls.generate_character_frame(
                bride_cutout=bride_cutout,
                groom_cutout=groom_cutout,
                frame_idx=idx,
                total_frames=total_frames,
                fps=fps,
                motion_preset=motion_preset,
                canvas_width=canvas_width,
                canvas_height=canvas_height,
                **kwargs
            )
