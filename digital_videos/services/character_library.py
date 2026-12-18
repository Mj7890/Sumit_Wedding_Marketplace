"""
Indian Wedding Couple Character Library and Rigging Service.

Provides reusable rigged Indian wedding character bodies for empty-background
video templates (archways, mandaps, royal floral courtyards). Supports face
docking calibration onto character collar/neck sockets with soft blending and
compositing onto ceremony backgrounds.
"""

import os
import io
import base64
import logging
from pathlib import Path
from typing import Optional, Union, Dict, Any, Tuple, List

from PIL import Image, ImageDraw, ImageFilter, ImageChops

try:
    from django.conf import settings
except ImportError:
    settings = None

logger = logging.getLogger(__name__)


class CharacterLibrary:
    """
    Catalog and rigging engine for Indian Wedding character bodies and face docking.
    """

    # Primary catalog entry for traditional royal Vedic ceremony attire
    ROYAL_VEDIC: Dict[str, Any] = {
        'key': 'ROYAL_VEDIC',
        'name': 'Royal Vedic Vivah',
        'file': 'media/characters/couple_royal_vedic.png',
        'bride_file': 'media/characters/bride_royal_lehenga.png',
        'groom_file': 'media/characters/groom_royal_sherwani.png',
        'reference_size': (1080, 1920),
        'bride_socket': {'left': 340, 'top': 635, 'width': 175, 'height': 185},
        'groom_socket': {'left': 595, 'top': 635, 'width': 185, 'height': 185},
        'neck_blend_radius': 6.0,
        'neck_softness': 0.18,
        'description': (
            'Traditional Royal Vedic wedding couple attire: Bride in crimson & gold '
            'zardosi lehenga with dupatta drape; Groom in ivory embroidered sherwani '
            'with royal crimson safa/pagdi and kalgi.'
        ),
    }

    # Preset catalog lookup
    CATALOG: Dict[str, Dict[str, Any]] = {
        'ROYAL_VEDIC': ROYAL_VEDIC,
        'royal_vedic': ROYAL_VEDIC,
        'vedic': ROYAL_VEDIC,
        'royal': ROYAL_VEDIC,
        'traditional': ROYAL_VEDIC,
        'lehenga_sherwani': ROYAL_VEDIC,
        'mandap': ROYAL_VEDIC,
        'arch': ROYAL_VEDIC,
    }

    # In-memory image cache
    _cache: Dict[str, Image.Image] = {}

    @classmethod
    def is_empty_background(cls, image_source: Any, clip_data: Optional[Dict[str, Any]] = None) -> bool:
        """
        Determines whether a background image is an empty scene (lacking baked characters)
        or already has baked caricature/character drawings.
        Returns True for empty scenes (requiring couple body injection),
        False for baked scenes (e.g. scene2_couple_caricature.jpg).
        """
        if isinstance(clip_data, dict):
            if clip_data.get('has_baked_characters') is True:
                return False
            if clip_data.get('has_baked_characters') is False:
                return True
            if clip_data.get('inject_characters') is True or clip_data.get('inject_body') is True:
                return True
            if clip_data.get('background_type') == 'baked':
                return False
            if clip_data.get('background_type') == 'empty':
                return True

        if not image_source:
            return True

        src_str = str(image_source).strip().lower()

        # Known baked caricature backgrounds
        baked_patterns = [
            'scene2_couple_caricature',
            'couple_caricature',
            'caricature_baked',
            'baked_character',
            'with_couple',
        ]
        if any(pat in src_str for pat in baked_patterns):
            return False

        # Known empty backgrounds (scene1_royal_arch, scene3_festive_celebration,
        # scene4_royal_mandap, scene_floral_garden) or any custom upload.
        return True

    @classmethod
    def get_body_image(cls, theme_or_preset: str = 'royal_vedic', canvas_width: int = 1080, canvas_height: int = 1920) -> Optional[Image.Image]:
        """
        Loads and returns the transparent couple character body RGBA Image.
        Uses in-memory cache to avoid disk re-reads across animation frames.
        """
        cache_key = f"{theme_or_preset}_{canvas_width}x{canvas_height}"
        if cache_key in cls._cache:
            return cls._cache[cache_key].copy()

        cfg = cls.get_couple_body(theme_or_preset)
        file_path = cfg.get('file', 'media/characters/couple_royal_vedic.png')
        img = cls.load_image(file_path)

        if img is None:
            # Fallback path candidates
            fallbacks = [
                'media/characters/couple_royal_vedic.png',
                os.path.join(settings.MEDIA_ROOT, 'characters', 'couple_royal_vedic.png') if settings else None,
                os.path.join(settings.BASE_DIR, 'media', 'characters', 'couple_royal_vedic.png') if settings else None,
            ]
            for fb in fallbacks:
                if fb and os.path.isfile(fb):
                    img = cls.load_image(fb)
                    if img:
                        break

        if img is None:
            logger.warning(f"Failed loading couple body image for theme '{theme_or_preset}'.")
            return None

        img_rgba = img.convert('RGBA')
        if img_rgba.size != (canvas_width, canvas_height):
            img_rgba = img_rgba.resize((canvas_width, canvas_height), Image.Resampling.LANCZOS)

        cls._cache[cache_key] = img_rgba
        return img_rgba.copy()

    @classmethod
    def get_couple_body(cls, theme_or_preset: str = 'royal_vedic') -> Dict[str, Any]:
        """
        Retrieves the character body configuration for the specified theme or preset.
        Falls back to ROYAL_VEDIC if unknown.
        """
        if not theme_or_preset:
            return cls.ROYAL_VEDIC.copy()

        key = str(theme_or_preset).strip().lower()
        for cat_key, preset in cls.CATALOG.items():
            if cat_key.lower() == key:
                return preset.copy()

        logger.info(f"Theme '{theme_or_preset}' not in character catalog; using default ROYAL_VEDIC.")
        return cls.ROYAL_VEDIC.copy()

    @classmethod
    def list_presets(cls) -> List[str]:
        """
        Returns a sorted list of unique preset keys in the library.
        """
        return sorted(list(set(p['key'] for p in cls.CATALOG.values())))

    @classmethod
    def _resolve_file_path(cls, path_or_rel: Union[str, Path]) -> Optional[str]:
        """
        Resolves a file path relative to Django base directory, media root, or working directory.
        """
        if not path_or_rel:
            return None

        clean_path = str(path_or_rel).lstrip('/')
        candidates = [
            clean_path,
            os.path.abspath(clean_path),
        ]

        try:
            if settings and settings.configured:
                if hasattr(settings, 'BASE_DIR'):
                    candidates.append(os.path.join(str(settings.BASE_DIR), clean_path))
                if hasattr(settings, 'MEDIA_ROOT'):
                    candidates.append(os.path.join(str(settings.MEDIA_ROOT), clean_path.replace('media/', '', 1)))
        except Exception:
            pass

        for cand in candidates:
            if os.path.isfile(cand):
                return os.path.abspath(cand)

        return None

    @classmethod
    def load_image(cls, source: Any) -> Optional[Image.Image]:
        """
        Loads a PIL Image from an Image object, file path, media URL, or data URI.
        Returns None if loading fails.
        """
        if source is None:
            return None

        if isinstance(source, Image.Image):
            return source.copy()

        if isinstance(source, bytes):
            try:
                return Image.open(io.BytesIO(source))
            except Exception as e:
                logger.warning(f"Failed to load image from bytes: {e}")
                return None

        source_str = str(source).strip()

        # Handle base64 data URI
        if source_str.startswith('data:image/'):
            try:
                header, encoded = source_str.split(',', 1)
                img_data = base64.b64decode(encoded)
                return Image.open(io.BytesIO(img_data))
            except Exception as e:
                logger.warning(f"Failed to decode base64 data URI: {e}")
                return None

        # Resolve local file path
        resolved = cls._resolve_file_path(source_str)
        if resolved and os.path.isfile(resolved):
            try:
                return Image.open(resolved)
            except Exception as e:
                logger.warning(f"Failed to open image file '{resolved}': {e}")
                return None

        return None

    @classmethod
    def prepare_head_cutout(
        cls,
        head_image: Image.Image,
        target_w: int,
        target_h: int,
        neck_softness: float = 0.18,
        blur_radius: float = 6.0,
    ) -> Image.Image:
        """
        Converts a head cutout into a proportional, antialiased head asset
        with soft elliptical feathering and neck/collar gradient fading.
        """
        head_rgba = head_image.convert('RGBA')

        # Square center crop to maintain face proportions
        min_dim = min(head_rgba.width, head_rgba.height)
        crop_x = (head_rgba.width - min_dim) // 2
        crop_y = (head_rgba.height - min_dim) // 2
        square_head = head_rgba.crop((crop_x, crop_y, crop_x + min_dim, crop_y + min_dim))

        # Lanczos resize to target socket size
        target_w = max(10, int(target_w))
        target_h = max(10, int(target_h))
        resized_head = square_head.resize((target_w, target_h), Image.Resampling.LANCZOS)

        # Build feathered elliptical alpha mask
        alpha_mask = Image.new('L', (target_w, target_h), 0)
        draw = ImageDraw.Draw(alpha_mask)
        pad_x = max(3, int(target_w * 0.04))
        pad_y = max(3, int(target_h * 0.04))
        draw.ellipse((pad_x, pad_y, target_w - pad_x, target_h - pad_y), fill=255)

        # Neck soft blending: bottom portion gradient fade
        if neck_softness > 0:
            fade_start = int(target_h * (1.0 - neck_softness))
            for y in range(fade_start, target_h):
                factor = 1.0 - (y - fade_start) / max(1, (target_h - fade_start))
                for x in range(target_w):
                    val = alpha_mask.getpixel((x, y))
                    if val > 0:
                        alpha_mask.putpixel((x, y), int(val * factor))

        # Soft edge blur
        if blur_radius > 0:
            alpha_mask = alpha_mask.filter(ImageFilter.GaussianBlur(radius=blur_radius))

        # Apply mask combined with original alpha
        r, g, b, orig_a = resized_head.split()
        combined_a = ImageChops.multiply(orig_a, alpha_mask)
        resized_head.putalpha(combined_a)

        return resized_head

    @classmethod
    def dock_faces_onto_body(
        cls,
        body_image: Optional[Union[Image.Image, str, Path]] = None,
        bride_head: Optional[Union[Image.Image, str, Path]] = None,
        groom_head: Optional[Union[Image.Image, str, Path]] = None,
        config: Optional[Dict[str, Any]] = None,
    ) -> Image.Image:
        """
        Pastes the bride head cutout at bride_socket and groom head cutout at groom_socket
        on top of the character body with soft neck/collar blending.

        Returns a single transparent RGBA image of the complete couple with custom faces.
        """
        # Resolve character body configuration
        preset_cfg = cls.ROYAL_VEDIC.copy()
        if isinstance(config, dict):
            preset_cfg.update(config)

        # Load or use body image
        if body_image is None:
            body_img = cls.load_image(preset_cfg.get('file'))
            if body_img is None:
                raise FileNotFoundError(f"Character body file not found: {preset_cfg.get('file')}")
        elif isinstance(body_image, (str, Path)):
            body_img = cls.load_image(body_image)
            if body_img is None:
                raise FileNotFoundError(f"Character body file not found: {body_image}")
        else:
            body_img = body_image

        body_rgba = body_img.convert('RGBA')
        result_couple = body_rgba.copy()

        # Calibration scale factors relative to reference canvas (1080, 1920)
        ref_w, ref_h = preset_cfg.get('reference_size', (1080, 1920))
        scale_x = body_rgba.width / float(ref_w)
        scale_y = body_rgba.height / float(ref_h)

        bride_sock = preset_cfg.get('bride_socket', cls.ROYAL_VEDIC['bride_socket'])
        groom_sock = preset_cfg.get('groom_socket', cls.ROYAL_VEDIC['groom_socket'])
        neck_softness = float(preset_cfg.get('neck_softness', 0.18))
        blur_radius = float(preset_cfg.get('neck_blend_radius', 6.0))

        # 1. Dock Bride Head
        if bride_head is not None:
            bride_img = cls.load_image(bride_head)
            if bride_img:
                target_bw = int(bride_sock['width'] * scale_x)
                target_bh = int(bride_sock['height'] * scale_y)
                pos_bx = int(bride_sock['left'] * scale_x)
                pos_by = int(bride_sock['top'] * scale_y)

                b_cutout = cls.prepare_head_cutout(
                    bride_img,
                    target_w=target_bw,
                    target_h=target_bh,
                    neck_softness=neck_softness,
                    blur_radius=blur_radius,
                )
                result_couple.paste(b_cutout, (pos_bx, pos_by), b_cutout)

        # 2. Dock Groom Head
        if groom_head is not None:
            groom_img = cls.load_image(groom_head)
            if groom_img:
                target_gw = int(groom_sock['width'] * scale_x)
                target_gh = int(groom_sock['height'] * scale_y)
                pos_gx = int(groom_sock['left'] * scale_x)
                pos_gy = int(groom_sock['top'] * scale_y)

                g_cutout = cls.prepare_head_cutout(
                    groom_img,
                    target_w=target_gw,
                    target_h=target_gh,
                    neck_softness=neck_softness,
                    blur_radius=blur_radius,
                )
                result_couple.paste(g_cutout, (pos_gx, pos_gy), g_cutout)

        return result_couple

    @classmethod
    def composite_couple_on_background(
        cls,
        background: Union[Image.Image, str, Path],
        couple_image: Union[Image.Image, str, Path],
        position: Tuple[int, int] = (0, 0),
        scale: float = 1.0,
    ) -> Image.Image:
        """
        Renders the complete couple naturally standing on the floor/stage
        of any ceremony background image (e.g. scene1_royal_arch.jpg or scene4_royal_mandap.jpg).

        Returns the composite Image.
        """
        # Load background
        if isinstance(background, (str, Path)):
            bg_img = cls.load_image(background)
            if bg_img is None:
                raise FileNotFoundError(f"Background image not found: {background}")
        else:
            bg_img = background

        orig_mode = bg_img.mode
        composite_bg = bg_img.convert('RGBA')

        # Load couple image
        if isinstance(couple_image, (str, Path)):
            c_img = cls.load_image(couple_image)
            if c_img is None:
                raise FileNotFoundError(f"Couple image not found: {couple_image}")
        else:
            c_img = couple_image

        c_rgba = c_img.convert('RGBA')

        # Apply scaling if needed
        if abs(scale - 1.0) > 0.001:
            target_w = max(10, int(c_rgba.width * scale))
            target_h = max(10, int(c_rgba.height * scale))
            c_rgba = c_rgba.resize((target_w, target_h), Image.Resampling.LANCZOS)

        # Paste couple on background
        pos_x, pos_y = int(position[0]), int(position[1])
        composite_bg.paste(c_rgba, (pos_x, pos_y), c_rgba)

        # Preserve original mode if RGB
        if orig_mode == 'RGB':
            return composite_bg.convert('RGB')
        return composite_bg
