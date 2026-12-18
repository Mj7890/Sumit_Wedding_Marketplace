"""
cards/services/particle_engine.py

Procedural Festive Particle Dynamics Engine for Arts By Graphic Video Studio.
Zero-cost, CPU-based dynamic particle generator using Pillow.

Supports presets:
- 'rose_petals': Cascading red/crimson/blush rose petals with horizontal sinusoidal flutter
                 and rotational 3D tumble.
- 'marigold_shower': Indian wedding Genda Phool blossoms drifting downward with soft angular spin.
- 'gold_confetti': Shimmering metallic 24K gold foil ribbons and diamond starlets with alpha twinkle.
- 'fairy_sparkles': Floating ambient golden bokeh discs and breathing firefly specks.
- 'none': Returns an empty transparent RGBA canvas.
"""

import math
import random
import logging
import threading
from concurrent.futures import ThreadPoolExecutor
from typing import List, Dict, Any, Optional, Tuple
from PIL import Image, ImageDraw

logger = logging.getLogger(__name__)


def _apply_alpha_modulation(sprite: Image.Image, alpha_factor: float) -> Image.Image:
    """
    Fast lookup-table alpha modulation for transparent RGBA PIL images.
    """
    if alpha_factor >= 0.98:
        return sprite
    alpha_factor = max(0.0, min(1.0, float(alpha_factor)))
    r, g, b, a = sprite.split()
    lut = [int(i * alpha_factor) for i in range(256)]
    a_mod = a.point(lut)
    return Image.merge('RGBA', (r, g, b, a_mod))


class ParticleDynamicsEngine:
    """
    High-performance procedural particle generator for celebratory wedding video cards.
    Generates transparent RGBA particle overlay frames ready for multi-layer compositing.
    """

    PRESET_ROSE_PETALS = 'rose_petals'
    PRESET_MARIGOLD_SHOWER = 'marigold_shower'
    PRESET_GOLD_CONFETTI = 'gold_confetti'
    PRESET_FAIRY_SPARKLES = 'fairy_sparkles'
    PRESET_NONE = 'none'

    SUPPORTED_PRESETS: Tuple[str, ...] = (
        PRESET_ROSE_PETALS,
        PRESET_MARIGOLD_SHOWER,
        PRESET_GOLD_CONFETTI,
        PRESET_FAIRY_SPARKLES,
        PRESET_NONE,
    )

    # Internal caches for deterministic particle pools and pre-rendered sprites
    _lock = threading.Lock()
    _sprites_cache: Dict[str, Any] = {}
    _particles_cache: Dict[str, Any] = {}

    @classmethod
    def get_supported_presets(cls) -> List[str]:
        """Returns the list of supported particle preset identifiers."""
        return list(cls.SUPPORTED_PRESETS)

    # -------------------------------------------------------------------------
    # Sprite Builders (Procedural Pillow Vector Drawing)
    # -------------------------------------------------------------------------

    @classmethod
    def _build_rose_petal_sprite(
        cls,
        width: int,
        height: int,
        outer_color: Tuple[int, int, int, int],
        inner_color: Tuple[int, int, int, int],
        vein_color: Optional[Tuple[int, int, int, int]] = None,
    ) -> Image.Image:
        """
        Creates an organic curved rose petal with realistic cupped teardrop contour,
        inner color transition, and subtle petal vein highlight.
        """
        pad = 20
        size_w = width + pad
        size_h = height + pad
        im = Image.new('RGBA', (size_w, size_h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(im)
        cx, cy = size_w // 2, size_h // 2
        rx, ry = width // 2, height // 2

        # Outer petal contour: cupped teardrop with tapered base and rounded top
        pts_outer = []
        num_pts = 40
        for i in range(num_pts):
            angle = i * (2.0 * math.pi / num_pts)
            factor = 1.0 - 0.28 * math.sin(angle) + 0.08 * math.cos(2.0 * angle)
            px = cx + rx * math.cos(angle) * factor
            py = cy + ry * math.sin(angle)
            pts_outer.append((px, py))
        draw.polygon(pts_outer, fill=outer_color)

        # Inner color layer for natural petal depth
        pts_inner = []
        for i in range(num_pts):
            angle = i * (2.0 * math.pi / num_pts)
            factor = 1.0 - 0.28 * math.sin(angle) + 0.08 * math.cos(2.0 * angle)
            px = cx + (rx * 0.72) * math.cos(angle) * factor
            py = cy - 2 + (ry * 0.70) * math.sin(angle)
            pts_inner.append((px, py))
        draw.polygon(pts_inner, fill=inner_color)

        # Delicate center vein
        if vein_color is None:
            vein_color = (
                min(255, inner_color[0] + 30),
                min(255, inner_color[1] + 20),
                min(255, inner_color[2] + 20),
                max(60, inner_color[3] // 2),
            )
        draw.line([(cx, cy + ry * 0.55), (cx, cy - ry * 0.45)], fill=vein_color, width=1)
        return im

    @classmethod
    def _build_marigold_sprite(
        cls,
        diameter: int,
        palette_type: str = 'gold',
    ) -> Image.Image:
        """
        Creates an authentic Indian wedding Genda Phool (marigold) blossom head
        with 4 concentric rings of ruffled, overlapping petals and central pistil.
        """
        pad = 24
        size = diameter + pad
        im = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(im)
        cx, cy = size // 2, size // 2
        r_outer = diameter // 2

        if palette_type == 'orange':
            c_outer = (255, 120, 0, 240)
            c_mid = (255, 165, 10, 245)
            c_inner = (225, 85, 0, 250)
            c_core = (170, 50, 0, 255)
        elif palette_type == 'yellow':
            c_outer = (255, 215, 20, 240)
            c_mid = (255, 185, 0, 245)
            c_inner = (240, 135, 0, 250)
            c_core = (190, 75, 0, 255)
        elif palette_type == 'flame':
            c_outer = (255, 95, 10, 240)
            c_mid = (255, 175, 15, 245)
            c_inner = (235, 75, 0, 250)
            c_core = (160, 40, 0, 255)
        else:  # 'gold'
            c_outer = (255, 190, 10, 240)
            c_mid = (255, 145, 0, 245)
            c_inner = (230, 100, 0, 250)
            c_core = (180, 60, 0, 255)

        # Concentric petal rings
        layers = [
            (16, r_outer * 0.90, r_outer * 0.32, c_outer),
            (14, r_outer * 0.68, r_outer * 0.28, c_mid),
            (10, r_outer * 0.44, r_outer * 0.24, c_inner),
            (7,  r_outer * 0.24, r_outer * 0.18, c_core),
        ]
        for petal_count, dist, petal_r, color in layers:
            for i in range(petal_count):
                ang = i * (2.0 * math.pi / petal_count) + (dist * 0.15)
                px = cx + dist * math.cos(ang)
                py = cy + dist * math.sin(ang)
                draw.ellipse([px - petal_r, py - petal_r, px + petal_r, py + petal_r], fill=color)

        # Central dense core dot
        core_r = max(3, int(r_outer * 0.12))
        draw.ellipse([cx - core_r, cy - core_r, cx + core_r, cy + core_r], fill=c_core)
        return im

    @classmethod
    def _build_confetti_ribbon_sprite(
        cls,
        width: int,
        height: int,
        base_color: Tuple[int, int, int, int],
        highlight_color: Tuple[int, int, int, int],
    ) -> Image.Image:
        """
        Creates a metallic gold foil rectangular ribbon strip with specular edge streak.
        """
        pad = 16
        sw, sh = width + pad, height + pad
        im = Image.new('RGBA', (sw, sh), (0, 0, 0, 0))
        draw = ImageDraw.Draw(im)
        x0, y0 = pad // 2, pad // 2
        skew = 4

        # Foil parallelogram
        pts = [
            (x0 + skew, y0),
            (x0 + width + skew, y0),
            (x0 + width, y0 + height),
            (x0, y0 + height),
        ]
        draw.polygon(pts, fill=base_color)

        # Specular metallic sheen stripe
        hw = max(2, width // 3)
        pts_hi = [
            (x0 + skew + 2, y0),
            (x0 + skew + 2 + hw, y0),
            (x0 + 2 + hw, y0 + height),
            (x0 + 2, y0 + height),
        ]
        draw.polygon(pts_hi, fill=highlight_color)
        return im

    @classmethod
    def _build_confetti_starlet_sprite(
        cls,
        size: int,
        outer_color: Tuple[int, int, int, int],
        center_color: Tuple[int, int, int, int],
    ) -> Image.Image:
        """
        Creates a 4-point or 8-point metallic starlet with radiant core.
        """
        pad = 16
        full_size = size + pad
        im = Image.new('RGBA', (full_size, full_size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(im)
        cx, cy = full_size // 2, full_size // 2
        r_out = size // 2
        r_in = max(3, r_out // 4)

        star_pts = []
        for i in range(8):
            a = i * (math.pi / 4.0)
            r = r_out if i % 2 == 0 else r_in
            star_pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        draw.polygon(star_pts, fill=outer_color)

        # Radiant center diamond
        core_r = max(2, r_out // 3)
        draw.ellipse([cx - core_r, cy - core_r, cx + core_r, cy + core_r], fill=center_color)
        return im

    @classmethod
    def _build_bokeh_orb_sprite(
        cls,
        radius: int,
        rgb_color: Tuple[int, int, int] = (255, 225, 130),
        peak_alpha: int = 120,
    ) -> Image.Image:
        """
        Creates a soft translucent ambient bokeh disc with smooth radial alpha falloff.
        """
        pad = 8
        size = (radius * 2) + pad
        im = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(im)
        cx, cy = size // 2, size // 2

        # Step-wise concentric circles for smooth radial gradient
        for r in range(radius, 0, -2):
            frac = 1.0 - (r / float(radius))
            alpha = int(peak_alpha * (frac ** 1.35))
            draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(rgb_color[0], rgb_color[1], rgb_color[2], alpha))
        return im

    @classmethod
    def _build_firefly_glint_sprite(
        cls,
        ray_length: int,
        core_color: Tuple[int, int, int, int] = (255, 255, 230, 255),
        ray_color: Tuple[int, int, int, int] = (255, 245, 190, 190),
    ) -> Image.Image:
        """
        Creates an intense firefly speck with 4 tapered cross-glint rays.
        """
        pad = 12
        size = (ray_length * 2) + pad
        im = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(im)
        cx, cy = size // 2, size // 2

        # Horizontal ray
        draw.line([(cx - ray_length, cy), (cx + ray_length, cy)], fill=ray_color, width=2)
        # Vertical ray
        draw.line([(cx, cy - ray_length), (cx, cy + ray_length)], fill=ray_color, width=2)

        # Diagonals (subtle micro rays)
        micro_len = ray_length * 0.45
        draw.line([(cx - micro_len, cy - micro_len), (cx + micro_len, cy + micro_len)], fill=ray_color, width=1)
        draw.line([(cx - micro_len, cy + micro_len), (cx + micro_len, cy - micro_len)], fill=ray_color, width=1)

        # Brilliant central core
        cr = max(2, int(ray_length * 0.16))
        draw.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], fill=core_color)
        return im

    # -------------------------------------------------------------------------
    # Preset Cache Initialization
    # -------------------------------------------------------------------------

    @classmethod
    def _init_rose_petals(cls) -> Dict[str, Any]:
        """Initializes sprite templates and deterministic particle pool for rose petals."""
        sprites = [
            # 0: Crimson Red
            cls._build_rose_petal_sprite(42, 54, (195, 20, 38, 235), (225, 40, 60, 210)),
            # 1: Deep Velvet Burgundy
            cls._build_rose_petal_sprite(46, 58, (150, 15, 30, 235), (180, 25, 45, 210)),
            # 2: Scarlet Ruby
            cls._build_rose_petal_sprite(40, 52, (220, 25, 45, 240), (245, 55, 75, 220)),
            # 3: Blush Rose
            cls._build_rose_petal_sprite(42, 54, (235, 80, 110, 230), (250, 120, 145, 210)),
            # 4: Coral Rose
            cls._build_rose_petal_sprite(44, 56, (220, 60, 70, 235), (245, 90, 100, 215)),
            # 5: Underside Matte Crimson
            cls._build_rose_petal_sprite(42, 54, (175, 35, 55, 220), (200, 65, 85, 200)),
        ]

        # 50 cascading rose petals (within 40-60 requirement)
        rng = random.Random(101)
        particles = []
        for _ in range(50):
            particles.append({
                'x0_norm': rng.uniform(-0.06, 1.06),
                'y0_norm': rng.uniform(-0.10, 1.10),
                'vy_norm': rng.uniform(0.065, 0.135),    # ~125 - 260 px/s at 1920h
                'amp_x_norm': rng.uniform(0.035, 0.095), # horizontal sway amplitude
                'freq_x': rng.uniform(1.2, 2.5),         # rad/s
                'phase_x': rng.uniform(0.0, 2.0 * math.pi),
                'freq_tumble': rng.uniform(1.6, 3.4),    # 3D tumbling rotation
                'phase_tumble': rng.uniform(0.0, 2.0 * math.pi),
                'spin_rate': rng.uniform(-1.2, 1.2),     # in-plane rotation rad/s
                'base_rot': rng.uniform(0.0, 360.0),
                'scale': rng.uniform(0.85, 1.25),
                'sprite_idx': rng.randint(0, 4),
            })

        return {'sprites': sprites, 'particles': particles}

    @classmethod
    def _init_marigold_shower(cls) -> Dict[str, Any]:
        """Initializes sprite templates and deterministic particle pool for marigold shower."""
        sprites = [
            # 0: Golden Yellow (diameter 52)
            cls._build_marigold_sprite(52, 'yellow'),
            # 1: Saffron Orange (diameter 56)
            cls._build_marigold_sprite(56, 'orange'),
            # 2: Royal Gold (diameter 48)
            cls._build_marigold_sprite(48, 'gold'),
            # 3: Flame Dual-Tone (diameter 54)
            cls._build_marigold_sprite(54, 'flame'),
        ]

        # 38 marigold blossom heads (within 30-45 requirement)
        rng = random.Random(202)
        particles = []
        for _ in range(38):
            particles.append({
                'x0_norm': rng.uniform(-0.06, 1.06),
                'y0_norm': rng.uniform(-0.10, 1.10),
                'vy_norm': rng.uniform(0.055, 0.110),    # ~105 - 210 px/s at 1920h
                'amp_x_norm': rng.uniform(0.025, 0.065), # gentle sway
                'freq_x': rng.uniform(0.8, 1.8),
                'phase_x': rng.uniform(0.0, 2.0 * math.pi),
                'spin_rate': rng.uniform(-1.8, 1.8),     # angular spin rad/s
                'base_rot': rng.uniform(0.0, 360.0),
                'freq_tilt': rng.uniform(1.0, 2.2),      # soft 3D perspective tilt
                'phase_tilt': rng.uniform(0.0, 2.0 * math.pi),
                'scale': rng.uniform(0.85, 1.30),
                'sprite_idx': rng.randint(0, 3),
            })

        return {'sprites': sprites, 'particles': particles}

    @classmethod
    def _init_gold_confetti(cls) -> Dict[str, Any]:
        """Initializes sprite templates and deterministic particle pool for gold confetti."""
        # Metallic ribbons
        ribbon_sprites = [
            # 0: 24K Royal Gold
            cls._build_confetti_ribbon_sprite(12, 32, (255, 215, 0, 245), (255, 255, 200, 220)),
            # 1: Champagne Gold
            cls._build_confetti_ribbon_sprite(14, 34, (245, 210, 110, 245), (255, 250, 220, 230)),
            # 2: Pale Metallic Foil
            cls._build_confetti_ribbon_sprite(10, 28, (255, 245, 160, 250), (255, 255, 255, 240)),
            # 3: Copper Bronze Gold
            cls._build_confetti_ribbon_sprite(12, 30, (230, 160, 60, 245), (255, 220, 140, 220)),
        ]
        # Starlets
        star_sprites = [
            # 0: Radiant 8-point gold starlet
            cls._build_confetti_starlet_sprite(28, (255, 225, 75, 245), (255, 255, 230, 255)),
            # 1: Shimmering champagne starlet
            cls._build_confetti_starlet_sprite(22, (255, 240, 140, 240), (255, 255, 255, 255)),
        ]

        # 60 total confetti particles: 36 ribbons + 24 starlets (within 50-70 requirement)
        rng = random.Random(303)
        particles = []

        # Ribbons (36)
        for _ in range(36):
            particles.append({
                'type': 'ribbon',
                'x0_norm': rng.uniform(-0.06, 1.06),
                'y0_norm': rng.uniform(-0.10, 1.10),
                'vy_norm': rng.uniform(0.09, 0.19),      # ~170 - 365 px/s at 1920h
                'amp_x_norm': rng.uniform(0.03, 0.08),
                'freq_x': rng.uniform(1.8, 4.0),
                'phase_x': rng.uniform(0.0, 2.0 * math.pi),
                'freq_tumble_x': rng.uniform(2.2, 5.0),  # 3D foil tumble
                'phase_tumble_x': rng.uniform(0.0, 2.0 * math.pi),
                'freq_tumble_y': rng.uniform(1.5, 3.5),
                'phase_tumble_y': rng.uniform(0.0, 2.0 * math.pi),
                'spin_rate': rng.uniform(-2.5, 2.5),
                'base_rot': rng.uniform(0.0, 360.0),
                'scale': rng.uniform(0.85, 1.30),
                'sprite_idx': rng.randint(0, 3),
            })

        # Starlets (24)
        for _ in range(24):
            particles.append({
                'type': 'starlet',
                'x0_norm': rng.uniform(-0.06, 1.06),
                'y0_norm': rng.uniform(-0.10, 1.10),
                'vy_norm': rng.uniform(0.08, 0.16),
                'amp_x_norm': rng.uniform(0.02, 0.06),
                'freq_x': rng.uniform(2.0, 4.5),
                'phase_x': rng.uniform(0.0, 2.0 * math.pi),
                'freq_twinkle': rng.uniform(3.0, 7.5),   # alpha twinkle frequency
                'phase_twinkle': rng.uniform(0.0, 2.0 * math.pi),
                'spin_rate': rng.uniform(3.5, 7.5),      # fast celebratory spin
                'base_rot': rng.uniform(0.0, 360.0),
                'scale': rng.uniform(0.80, 1.25),
                'sprite_idx': rng.randint(0, 1),
            })

        return {'ribbon_sprites': ribbon_sprites, 'star_sprites': star_sprites, 'particles': particles}

    @classmethod
    def _init_fairy_sparkles(cls) -> Dict[str, Any]:
        """Initializes sprite templates and deterministic particle pool for fairy sparkles."""
        # Golden Bokeh Discs (radii 18, 26, 36)
        bokeh_sprites = [
            cls._build_bokeh_orb_sprite(18, (255, 230, 130), 125),
            cls._build_bokeh_orb_sprite(26, (255, 215, 90), 115),
            cls._build_bokeh_orb_sprite(36, (255, 245, 175), 95),
        ]
        # Firefly Glint Specks (ray lengths 14, 20)
        glint_sprites = [
            cls._build_firefly_glint_sprite(14, (255, 255, 235, 255), (255, 240, 180, 195)),
            cls._build_firefly_glint_sprite(20, (255, 255, 250, 255), (255, 230, 140, 190)),
        ]

        # 45 total ambient particles: 25 bokeh discs + 20 firefly specks (within 40-50 requirement)
        rng = random.Random(404)
        particles = []

        # Bokeh Orbs (25)
        for _ in range(25):
            particles.append({
                'type': 'bokeh',
                'x0_norm': rng.uniform(0.02, 0.98),
                'y0_norm': rng.uniform(0.02, 0.98),
                'vx_norm': rng.uniform(-0.015, 0.015),   # slow ambient floating drift
                'vy_norm': rng.uniform(-0.018, 0.022),
                'freq_pulse': rng.uniform(1.2, 3.2),    # breathing luminance pulse
                'phase_pulse': rng.uniform(0.0, 2.0 * math.pi),
                'phase_x': rng.uniform(0.0, 2.0 * math.pi),
                'phase_y': rng.uniform(0.0, 2.0 * math.pi),
                'scale': rng.uniform(0.85, 1.30),
                'sprite_idx': rng.randint(0, 2),
            })

        # Firefly Specks (20)
        for _ in range(20):
            particles.append({
                'type': 'firefly',
                'x0_norm': rng.uniform(0.02, 0.98),
                'y0_norm': rng.uniform(0.02, 0.98),
                'vx_norm': rng.uniform(-0.012, 0.012),
                'vy_norm': rng.uniform(-0.015, 0.018),
                'freq_sparkle': rng.uniform(2.5, 6.0),  # shimmering twinkle
                'phase_sparkle': rng.uniform(0.0, 2.0 * math.pi),
                'phase_x': rng.uniform(0.0, 2.0 * math.pi),
                'phase_y': rng.uniform(0.0, 2.0 * math.pi),
                'spin_rate': rng.uniform(-1.0, 1.0),
                'base_rot': rng.uniform(0.0, 360.0),
                'scale': rng.uniform(0.85, 1.25),
                'sprite_idx': rng.randint(0, 1),
            })

        return {'bokeh_sprites': bokeh_sprites, 'glint_sprites': glint_sprites, 'particles': particles}

    @classmethod
    def _get_preset_data(cls, preset: str) -> Optional[Dict[str, Any]]:
        """Thread-safe lazy initialization and retrieval of preset assets."""
        if preset in cls._particles_cache:
            return cls._particles_cache[preset]

        with cls._lock:
            if preset in cls._particles_cache:
                return cls._particles_cache[preset]

            data = None
            if preset == cls.PRESET_ROSE_PETALS:
                data = cls._init_rose_petals()
            elif preset == cls.PRESET_MARIGOLD_SHOWER:
                data = cls._init_marigold_shower()
            elif preset == cls.PRESET_GOLD_CONFETTI:
                data = cls._init_gold_confetti()
            elif preset == cls.PRESET_FAIRY_SPARKLES:
                data = cls._init_fairy_sparkles()

            if data is not None:
                cls._particles_cache[preset] = data
            return data

    # -------------------------------------------------------------------------
    # Procedural Frame Renderers per Preset
    # -------------------------------------------------------------------------

    @classmethod
    def _render_rose_petals(
        cls,
        canvas: Image.Image,
        t: float,
        canvas_width: int,
        canvas_height: int,
        data: Dict[str, Any],
    ) -> None:
        """Renders tumbling and fluttering rose petals with 3D orientation scaling."""
        sprites = data['sprites']
        particles = data['particles']
        span_y = 1.20  # normalized vertical cycle span (from -0.10 to 1.10)
        geom_scale = min(canvas_width / 1080.0, canvas_height / 1920.0)

        for p in particles:
            # Deterministic modulo wrap-around
            y_norm = -0.10 + ((p['y0_norm'] - (-0.10) + p['vy_norm'] * t) % span_y)
            x_norm = p['x0_norm'] + p['amp_x_norm'] * math.sin(p['freq_x'] * t + p['phase_x'])

            px = int(x_norm * canvas_width)
            py = int(y_norm * canvas_height)

            # 3D tumbling rotation
            tumble = math.cos(p['freq_tumble'] * t + p['phase_tumble'])
            # When tumble < 0, petal reveals its matte underside
            sprite_idx = 5 if tumble < 0.0 else p['sprite_idx']
            spr = sprites[sprite_idx]

            sx = max(0.10, abs(tumble)) * p['scale'] * geom_scale
            sy = p['scale'] * geom_scale
            nw = max(4, int(spr.width * sx))
            nh = max(4, int(spr.height * sy))

            # Resize & rotate
            transformed = spr.resize((nw, nh), Image.Resampling.BILINEAR)
            rot_deg = p['base_rot'] + math.degrees(p['spin_rate'] * t) + 14.0 * math.sin(1.8 * t)
            rotated = transformed.rotate(rot_deg, resample=Image.Resampling.BILINEAR, expand=True)

            dest_x = px - rotated.width // 2
            dest_y = py - rotated.height // 2
            canvas.paste(rotated, (dest_x, dest_y), rotated)

    @classmethod
    def _render_marigold_shower(
        cls,
        canvas: Image.Image,
        t: float,
        canvas_width: int,
        canvas_height: int,
        data: Dict[str, Any],
    ) -> None:
        """Renders drifting marigold blossom heads with soft angular spin."""
        sprites = data['sprites']
        particles = data['particles']
        span_y = 1.20
        geom_scale = min(canvas_width / 1080.0, canvas_height / 1920.0)

        for p in particles:
            y_norm = -0.10 + ((p['y0_norm'] - (-0.10) + p['vy_norm'] * t) % span_y)
            x_norm = p['x0_norm'] + p['amp_x_norm'] * math.sin(p['freq_x'] * t + p['phase_x'])

            px = int(x_norm * canvas_width)
            py = int(y_norm * canvas_height)

            spr = sprites[p['sprite_idx']]

            # Soft 3D perspective tilt
            tilt = math.cos(p['freq_tilt'] * t + p['phase_tilt'])
            sy = (0.84 + 0.16 * abs(tilt)) * p['scale'] * geom_scale
            sx = (0.90 + 0.10 * abs(math.sin(p['freq_tilt'] * t))) * p['scale'] * geom_scale

            nw = max(4, int(spr.width * sx))
            nh = max(4, int(spr.height * sy))

            transformed = spr.resize((nw, nh), Image.Resampling.BILINEAR)
            rot_deg = p['base_rot'] + math.degrees(p['spin_rate'] * t)
            rotated = transformed.rotate(rot_deg, resample=Image.Resampling.BILINEAR, expand=True)

            dest_x = px - rotated.width // 2
            dest_y = py - rotated.height // 2
            canvas.paste(rotated, (dest_x, dest_y), rotated)

    @classmethod
    def _render_gold_confetti(
        cls,
        canvas: Image.Image,
        t: float,
        canvas_width: int,
        canvas_height: int,
        data: Dict[str, Any],
    ) -> None:
        """Renders tumbling metallic gold ribbons and twinkling starlets."""
        ribbon_sprites = data['ribbon_sprites']
        star_sprites = data['star_sprites']
        particles = data['particles']
        span_y = 1.20
        geom_scale = min(canvas_width / 1080.0, canvas_height / 1920.0)

        for p in particles:
            y_norm = -0.10 + ((p['y0_norm'] - (-0.10) + p['vy_norm'] * t) % span_y)
            x_norm = p['x0_norm'] + p['amp_x_norm'] * math.sin(p['freq_x'] * t + p['phase_x'])

            px = int(x_norm * canvas_width)
            py = int(y_norm * canvas_height)

            if p['type'] == 'ribbon':
                spr = ribbon_sprites[p['sprite_idx']]
                tumble_x = math.cos(p['freq_tumble_x'] * t + p['phase_tumble_x'])
                tumble_y = math.sin(p['freq_tumble_y'] * t + p['phase_tumble_y'])

                sx = max(0.08, abs(tumble_x)) * p['scale'] * geom_scale
                sy = max(0.12, abs(tumble_y)) * p['scale'] * geom_scale
                nw = max(3, int(spr.width * sx))
                nh = max(3, int(spr.height * sy))

                transformed = spr.resize((nw, nh), Image.Resampling.BILINEAR)
                # Specular glint boost when foil faces lighting angle
                if abs(tumble_x) > 0.88:
                    transformed = _apply_alpha_modulation(transformed, 1.0)

                rot_deg = p['base_rot'] + math.degrees(p['spin_rate'] * t)
                rotated = transformed.rotate(rot_deg, resample=Image.Resampling.BILINEAR, expand=True)
                canvas.paste(rotated, (px - rotated.width // 2, py - rotated.height // 2), rotated)

            else:  # 'starlet'
                spr = star_sprites[p['sprite_idx']]
                # Alpha twinkle calculation
                twinkle_val = math.sin(p['freq_twinkle'] * t + p['phase_twinkle'])
                alpha_factor = 0.40 + 0.60 * (twinkle_val * twinkle_val)

                scale_val = p['scale'] * geom_scale * (0.88 + 0.24 * (twinkle_val * twinkle_val))
                nw = max(4, int(spr.width * scale_val))
                nh = max(4, int(spr.height * scale_val))

                transformed = spr.resize((nw, nh), Image.Resampling.BILINEAR)
                transformed = _apply_alpha_modulation(transformed, alpha_factor)

                rot_deg = p['base_rot'] + math.degrees(p['spin_rate'] * t)
                rotated = transformed.rotate(rot_deg, resample=Image.Resampling.BILINEAR, expand=True)
                canvas.paste(rotated, (px - rotated.width // 2, py - rotated.height // 2), rotated)

    @classmethod
    def _render_fairy_sparkles(
        cls,
        canvas: Image.Image,
        t: float,
        canvas_width: int,
        canvas_height: int,
        data: Dict[str, Any],
    ) -> None:
        """Renders ambient floating golden bokeh discs and breathing firefly specks."""
        bokeh_sprites = data['bokeh_sprites']
        glint_sprites = data['glint_sprites']
        particles = data['particles']
        geom_scale = min(canvas_width / 1080.0, canvas_height / 1920.0)

        for p in particles:
            if p['type'] == 'bokeh':
                # Slow ambient wander
                x_norm = (p['x0_norm'] + p['vx_norm'] * t + 0.020 * math.cos(0.9 * t + p['phase_x'])) % 1.0
                y_norm = (p['y0_norm'] + p['vy_norm'] * t + 0.015 * math.sin(0.8 * t + p['phase_y'])) % 1.0

                px = int(x_norm * canvas_width)
                py = int(y_norm * canvas_height)

                spr = bokeh_sprites[p['sprite_idx']]
                pulse_val = math.sin(p['freq_pulse'] * t + p['phase_pulse'])
                alpha_factor = 0.35 + 0.65 * (pulse_val * pulse_val)

                scale_val = p['scale'] * geom_scale * (0.90 + 0.15 * (pulse_val * pulse_val))
                nw = max(6, int(spr.width * scale_val))
                nh = max(6, int(spr.height * scale_val))

                transformed = spr.resize((nw, nh), Image.Resampling.BILINEAR)
                transformed = _apply_alpha_modulation(transformed, alpha_factor)

                canvas.paste(transformed, (px - transformed.width // 2, py - transformed.height // 2), transformed)

            else:  # 'firefly'
                x_norm = (p['x0_norm'] + p['vx_norm'] * t + 0.022 * math.cos(1.2 * t + p['phase_x'])) % 1.0
                y_norm = (p['y0_norm'] + p['vy_norm'] * t + 0.018 * math.sin(1.1 * t + p['phase_y'])) % 1.0

                px = int(x_norm * canvas_width)
                py = int(y_norm * canvas_height)

                spr = glint_sprites[p['sprite_idx']]
                sparkle_val = math.sin(p['freq_sparkle'] * t + p['phase_sparkle'])
                alpha_factor = 0.40 + 0.60 * (sparkle_val * sparkle_val)

                scale_val = p['scale'] * geom_scale * (0.85 + 0.30 * (sparkle_val * sparkle_val))
                nw = max(4, int(spr.width * scale_val))
                nh = max(4, int(spr.height * scale_val))

                transformed = spr.resize((nw, nh), Image.Resampling.BILINEAR)
                transformed = _apply_alpha_modulation(transformed, alpha_factor)

                rot_deg = p['base_rot'] + math.degrees(p['spin_rate'] * t)
                rotated = transformed.rotate(rot_deg, resample=Image.Resampling.BILINEAR, expand=True)

                canvas.paste(rotated, (px - rotated.width // 2, py - rotated.height // 2), rotated)

    # -------------------------------------------------------------------------
    # Public API
    # -------------------------------------------------------------------------

    @classmethod
    def generate_particle_frame(
        cls,
        particle_preset: str,
        frame_idx: int,
        total_frames: int,
        fps: int = 15,
        canvas_width: int = 1080,
        canvas_height: int = 1920,
    ) -> Image.Image:
        """
        Generates a single transparent RGBA particle overlay frame for the given timestamp.

        Args:
            particle_preset: Effect preset name ('rose_petals', 'marigold_shower',
                             'gold_confetti', 'fairy_sparkles', 'none').
            frame_idx: Current zero-based frame index.
            total_frames: Total number of frames in the sequence.
            fps: Playback frames per second (default: 15).
            canvas_width: Canvas width in pixels (default: 1080).
            canvas_height: Canvas height in pixels (default: 1920).

        Returns:
            PIL Image in mode 'RGBA' with transparent background and rendered particles.
        """
        # Validate canvas dimensions
        canvas_width = max(64, int(canvas_width))
        canvas_height = max(64, int(canvas_height))
        canvas = Image.new('RGBA', (canvas_width, canvas_height), (0, 0, 0, 0))

        norm_preset = str(particle_preset or '').strip().lower()
        if not norm_preset or norm_preset in (cls.PRESET_NONE, 'empty', 'off', 'false'):
            return canvas

        data = cls._get_preset_data(norm_preset)
        if data is None:
            logger.warning(
                f"[ParticleDynamicsEngine] Unknown preset '{particle_preset}', "
                f"returning empty transparent canvas. Supported: {cls.SUPPORTED_PRESETS}"
            )
            return canvas

        fps_val = max(1.0, float(fps))
        frame_idx_val = max(0, int(frame_idx))
        t = frame_idx_val / fps_val

        if norm_preset == cls.PRESET_ROSE_PETALS:
            cls._render_rose_petals(canvas, t, canvas_width, canvas_height, data)
        elif norm_preset == cls.PRESET_MARIGOLD_SHOWER:
            cls._render_marigold_shower(canvas, t, canvas_width, canvas_height, data)
        elif norm_preset == cls.PRESET_GOLD_CONFETTI:
            cls._render_gold_confetti(canvas, t, canvas_width, canvas_height, data)
        elif norm_preset == cls.PRESET_FAIRY_SPARKLES:
            cls._render_fairy_sparkles(canvas, t, canvas_width, canvas_height, data)

        return canvas

    @classmethod
    def generate_particle_sequence(
        cls,
        particle_preset: str,
        total_frames: int,
        fps: int = 15,
        canvas_width: int = 1080,
        canvas_height: int = 1920,
    ) -> List[Image.Image]:
        """
        Generates an ordered list of transparent RGBA particle frames for an entire scene.

        Args:
            particle_preset: Effect preset name ('rose_petals', 'marigold_shower', etc.)
            total_frames: Number of frames to generate.
            fps: Playback frames per second (default: 15).
            canvas_width: Canvas width in pixels (default: 1080).
            canvas_height: Canvas height in pixels (default: 1920).

        Returns:
            List of PIL RGBA Images of length `total_frames`.
        """
        if total_frames <= 0:
            return []

        norm_preset = str(particle_preset or '').strip().lower()
        if not norm_preset or norm_preset in (cls.PRESET_NONE, 'empty', 'off', 'false'):
            return [Image.new('RGBA', (canvas_width, canvas_height), (0, 0, 0, 0)) for _ in range(total_frames)]

        # Pre-warm preset cache on the main thread so worker threads have zero initialization contention
        cls._get_preset_data(norm_preset)

        if total_frames == 1:
            return [cls.generate_particle_frame(norm_preset, 0, total_frames, fps, canvas_width, canvas_height)]

        # Parallelize frame generation across CPU cores
        max_workers = min(4, total_frames)
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [
                executor.submit(
                    cls.generate_particle_frame,
                    norm_preset,
                    idx,
                    total_frames,
                    fps,
                    canvas_width,
                    canvas_height,
                )
                for idx in range(total_frames)
            ]
            return [f.result() for f in futures]
