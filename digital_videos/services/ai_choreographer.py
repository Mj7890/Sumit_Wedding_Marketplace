"""
AI Event Choreographer Service for Arts By Graphic Video Studio.

Provides visual and dynamic motion choreography presets, particle overlay effects,
cultural verses, and lighting mood recommendations tailored for Indian wedding ceremonies.
Supports seamless Gemini Free Tier API integration with automatic instantaneous fallback
to a high-precision, rule-based dictionary engine.
"""

import os
import re
import json
import logging
from typing import Dict, Any, Optional, List

logger = logging.getLogger(__name__)

# Optional requests import for Gemini REST API calls
try:
    import requests
except ImportError:
    requests = None


class AIEventChoreographer:
    """
    AI Event Choreographer for automated cinematic wedding animation directing.
    Maps ceremonies to animated body motion presets, festive particle effects,
    lighting moods, and cultural poetry.
    """

    # Allowed Presets & Values
    MOTION_PRESETS = [
        'seated_haldi',
        'sangeet_bounce',
        'varmala_lean',
        'royal_namaste',
        'gentle_sway',
    ]

    PARTICLE_PRESETS = [
        'marigold_shower',
        'rose_petals',
        'gold_confetti',
        'fairy_sparkles',
        'none',
    ]

    LIGHTING_MOODS = [
        'warm_amber',
        'festive_pink',
        'royal_gold',
        'mandap_warmth',
    ]

    # Pre-configured ceremony rules & cultural verses
    CEREMONY_RULES = [
        {
            'category': 'auspicious',
            'keywords': [
                r'\bganesh\b', r'\bganesha\b', r'\bganpati\b', r'\bvinayak\b',
                r'\bvinayaka\b', r'\binvocation\b', r'\bauspicious\b', r'\bpooja\b',
                r'\bpuja\b', r'\bmangal\b', r'\bprarthana\b', r'\bshubharambh\b',
                r'\bvandana\b', r'\bom\b', r'\bdeva\b', r'\bblessing\b', r'\bblessings\b'
            ],
            'motion_preset': 'gentle_sway',
            'particle_preset': 'fairy_sparkles',
            'lighting_mood': 'royal_gold',
            'motion_intensity': 0.95,
            'verses': [
                "वक्रतुण्ड महाकाय सूर्यकोटि समप्रभ। निर्विघ्नं कुरु मे देव सर्वकार्येषु सर्वदा॥",
                "With divine grace and folded hands, seeking Lord Ganesha's blessings for an eternal journey of love.",
                "An auspicious beginning illuminated by holy mantras, warm blessings, and divine protection.",
            ]
        },
        {
            'category': 'haldi',
            'keywords': [
                r'\bhaldi\b', r'\bpithi\b', r'\bpeethi\b', r'\bturmeric\b',
                r'\bubtan\b', r'\btelbaan\b', r'\btel baan\b', r'\byellow\b',
                r'\bmangal snan\b'
            ],
            'motion_preset': 'seated_haldi',
            'particle_preset': 'marigold_shower',
            'lighting_mood': 'warm_amber',
            'motion_intensity': 1.10,
            'verses': [
                "हल्दी का रंग, अपनों का संग — Bathed in golden sunshine and auspicious celebrations of joy.",
                "Turmeric glow & golden celebrations — wrapped in sacred yellow hues, sweet laughter, and blessings.",
                "Sunlit laughter, fragrant ubtan, and hearts glowing with the warmth of wedding beginnings.",
            ]
        },
        {
            'category': 'mehendi',
            'keywords': [
                r'\bmehendi\b', r'\bmehndi\b', r'\bhenna\b', r'\bheena\b',
                r'\bmyndhi\b', r'\bintricate palms\b'
            ],
            'motion_preset': 'gentle_sway',
            'particle_preset': 'fairy_sparkles',
            'lighting_mood': 'festive_pink',
            'motion_intensity': 1.00,
            'verses': [
                "मेहंदी रचेगी गहरे प्यार के रंग — Henna hues of love, grace, and timeless celebration.",
                "Intricate swirls of dark green henna telling timeless stories of affection and devotion.",
                "Fragrant blossoms and gentle smiles as crimson henna paints the canvas of a new tomorrow.",
            ]
        },
        {
            'category': 'sangeet',
            'keywords': [
                r'\bsangeet\b', r'\bgarba\b', r'\bdandiya\b', r'\bcocktail\b',
                r'\bcocktails\b', r'\bdance\b', r'\bdancing\b', r'\bbaraat\b',
                r'\bbarat\b', r'\bdj\b', r'\bdisco\b', r'\bbhangra\b',
                r'\bbolly\b', r'\bmusical night\b', r'\bmusic\b', r'\bparty\b'
            ],
            'motion_preset': 'sangeet_bounce',
            'particle_preset': 'gold_confetti',
            'lighting_mood': 'festive_pink',
            'motion_intensity': 1.45,
            'verses': [
                "ताल से ताल मिले, धड़कन से धड़कन — Dance till dawn to the vibrant beats of celebration!",
                "Electric rhythm, twirling colors, and boundless joy under the shimmering festive lights.",
                "Let the dhol resonate and spirits soar as two families unite to celebrate the rhythm of love.",
            ]
        },
        {
            'category': 'reception',
            'keywords': [
                r'\breception\b', r'\bgrand reception\b', r'\bcelebration\b',
                r'\bcelebrations\b', r'\bdinner & dance\b', r'\bafter party\b',
                r'\bafterparty\b', r'\bbanquet\b', r'\bgala\b', r'\btoast\b'
            ],
            'motion_preset': 'royal_namaste',
            'particle_preset': 'gold_confetti',
            'lighting_mood': 'royal_gold',
            'motion_intensity': 1.05,
            'verses': [
                "स्वागतम और आभार — Regal welcome and grand celebration of two united souls.",
                "Together forever in royal grandeur — an enchanting evening of toasts, starlight, and shared dreams.",
                "Stepping together into forever, dressed in elegance and surrounded by everyone we hold dear.",
            ]
        },
        {
            'category': 'varmala',
            'keywords': [
                r'\bvarmala\b', r'\bvar mala\b', r'\bjaimala\b', r'\bjai mala\b',
                r'\bphera\b', r'\bpheras\b', r'\bphere\b', r'\bsaat phere\b',
                r'\bsaat pheras\b', r'\bmandap\b', r'\banand karaj\b',
                r'\bwedding\b', r'\bshaadi\b', r'\bshadi\b', r'\bvivaah\b',
                r'\bvivah\b', r'\bkanyadaan\b', r'\bsindoor\b', r'\blagna\b',
                r'\bhastamelap\b', r'\bhawan\b', r'\bnikah\b', r'\bwalima\b'
            ],
            'motion_preset': 'varmala_lean',
            'particle_preset': 'rose_petals',
            'lighting_mood': 'mandap_warmth',
            'motion_intensity': 1.15,
            'verses': [
                "सात फेरे, सात वचन — Two souls bound by sacred vows of love, honor, and destiny.",
                "Under the sacred mandap canopy, joined in holy fire and showers of fragrant red rose petals.",
                "A sacred promise of eternal companionship, sealed by divine blessings and timeless devotion.",
            ]
        },
    ]

    DEFAULT_CONFIG = {
        'category': 'general',
        'motion_preset': 'gentle_sway',
        'particle_preset': 'rose_petals',
        'lighting_mood': 'royal_gold',
        'motion_intensity': 1.00,
        'verses': [
            "A harmonious union of two souls, blessed with boundless love and eternal joy.",
            "Celebrating the sweet beginning of an extraordinary chapter of life and togetherness.",
            "Two lives, two hearts, joined in friendship and united forever in love.",
        ]
    }

    @classmethod
    def _get_api_key(cls) -> Optional[str]:
        """Safely fetch Gemini API Key from environment or Django settings."""
        key = os.environ.get('GEMINI_API_KEY') or os.environ.get('GOOGLE_API_KEY')
        if key:
            return key.strip()
        try:
            from django.conf import settings
            key = getattr(settings, 'GEMINI_API_KEY', None) or getattr(settings, 'GOOGLE_API_KEY', None)
            if key:
                return str(key).strip()
        except Exception:
            pass
        return None

    @classmethod
    def classify_rule_based(
        cls,
        event_name: str,
        scene_title: str = '',
        clip_index: int = 0
    ) -> Dict[str, Any]:
        """
        High-precision rule-based classifier for Indian wedding ceremonies.
        Works 100% offline with zero dependencies or API keys.
        """
        text = f"{event_name or ''} {scene_title or ''}".strip().lower()
        matched_rule = None

        for rule in cls.CEREMONY_RULES:
            for pattern in rule['keywords']:
                if re.search(pattern, text, re.IGNORECASE):
                    matched_rule = rule
                    break
            if matched_rule:
                break

        if not matched_rule:
            matched_rule = cls.DEFAULT_CONFIG

        # Select verse cycling through available couplets based on clip_index
        try:
            c_idx = int(clip_index)
        except (ValueError, TypeError):
            c_idx = 0

        verses = matched_rule['verses']
        selected_verse = verses[c_idx % len(verses)] if verses else ""

        return {
            'motion_preset': matched_rule['motion_preset'],
            'particle_preset': matched_rule['particle_preset'],
            'motion_intensity': float(matched_rule['motion_intensity']),
            'verse': selected_verse,
            'lighting_mood': matched_rule['lighting_mood'],
            'category': matched_rule['category'],
            'source': 'rule_based'
        }

    @classmethod
    def classify_gemini(
        cls,
        event_name: str,
        scene_title: str = '',
        clip_index: int = 0
    ) -> Optional[Dict[str, Any]]:
        """
        Optional Gemini Free Tier API integration.
        Calls gemini-1.5-flash with strict JSON formatting.
        Returns None on any error or timeout to allow seamless fallback.
        """
        api_key = cls._get_api_key()
        if not api_key or requests is None:
            return None

        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={api_key}"
        prompt = (
            "You are a master Indian wedding choreography director and art designer for Arts By Graphic.\n"
            f"Analyze wedding event: '{event_name}', scene: '{scene_title}'.\n"
            "Return a raw JSON object with EXACT keys:\n"
            f"- 'motion_preset': strictly one of {json.dumps(cls.MOTION_PRESETS)}\n"
            f"- 'particle_preset': strictly one of {json.dumps(cls.PARTICLE_PRESETS)}\n"
            "- 'motion_intensity': float between 0.8 and 1.5\n"
            f"- 'lighting_mood': strictly one of {json.dumps(cls.LIGHTING_MOODS)}\n"
            "- 'verse': an evocative cultural wedding couplet or poetic blessing in Hindi or English (1 sentence)\n"
            "Respond ONLY with raw JSON."
        )

        payload = {
            "contents": [{
                "parts": [{"text": prompt}]
            }],
            "generationConfig": {
                "temperature": 0.2,
                "response_mime_type": "application/json"
            }
        }

        try:
            response = requests.post(
                url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=3.5
            )
            if response.status_code != 200:
                logger.warning(
                    "Gemini API returned status %s: %s",
                    response.status_code,
                    response.text[:200]
                )
                return None

            data = response.json()
            raw_text = data['candidates'][0]['content']['parts'][0]['text'].strip()
            # Clean possible markdown wrapping
            if raw_text.startswith("```"):
                raw_text = re.sub(r"^```[a-zA-Z]*\n?", "", raw_text)
                raw_text = re.sub(r"\n?```$", "", raw_text)

            parsed = json.loads(raw_text.strip())

            # Validate returned fields
            motion_preset = parsed.get('motion_preset')
            if motion_preset not in cls.MOTION_PRESETS:
                return None

            particle_preset = parsed.get('particle_preset')
            if particle_preset not in cls.PARTICLE_PRESETS:
                return None

            lighting_mood = parsed.get('lighting_mood')
            if lighting_mood not in cls.LIGHTING_MOODS:
                return None

            try:
                motion_intensity = float(parsed.get('motion_intensity', 1.0))
                motion_intensity = max(0.5, min(2.0, round(motion_intensity, 2)))
            except (ValueError, TypeError):
                motion_intensity = 1.0

            verse = str(parsed.get('verse', '')).strip()
            if not verse:
                return None

            return {
                'motion_preset': motion_preset,
                'particle_preset': particle_preset,
                'motion_intensity': motion_intensity,
                'verse': verse,
                'lighting_mood': lighting_mood,
                'source': 'gemini_ai'
            }
        except Exception as exc:
            logger.warning("Gemini AI choreography query failed (%s); falling back to rule-based engine.", exc)
            return None

    @classmethod
    def choreograph_scene(
        cls,
        event_name: str,
        scene_title: str = '',
        clip_index: int = 0
    ) -> Dict[str, Any]:
        """
        Main choreographer entrypoint.
        Attempts Gemini AI if available; immediately falls back to built-in rule-based engine.
        Guaranteed to return valid dict with:
        - motion_preset
        - particle_preset
        - motion_intensity
        - verse
        - lighting_mood
        """
        # Try Gemini AI if API key is present
        if cls._get_api_key():
            ai_result = cls.classify_gemini(event_name, scene_title=scene_title, clip_index=clip_index)
            if ai_result:
                return ai_result

        # Instantaneous 100% offline fallback
        return cls.classify_rule_based(event_name, scene_title=scene_title, clip_index=clip_index)


__all__ = ['AIEventChoreographer']
