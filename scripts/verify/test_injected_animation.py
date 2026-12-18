"""
Verification test script for Injected Character Body, Docked Face Swapping,
Synchronized Kinematic Motion, 2.5D Revolving Camera Orbit, and Particle Layers.
"""

import os
import sys
import math
from pathlib import Path

# Add project root to sys.path
BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(BASE_DIR))

# Configure minimal Django settings if not already configured
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'wedding_marketplace.settings')
django.setup()

from PIL import Image
from digital_videos.services.video_engine import VideoInvitationEngine
from digital_videos.services.character_library import CharacterLibrary
from digital_videos.services.character_motion import CharacterMotionEngine


class MockProject:
    """Mock project object for testing rendering engine without modifying DB."""
    def __init__(self, title="Ananya & Rohan Vivah", bride_face=None, groom_face=None):
        self.pk = 9999
        self.title = title
        self.bride_name = "Ananya"
        self.groom_name = "Rohan"
        self.wedding_date = "December 18, 2026"
        self.venue = "The Royal Palace, Udaipur"
        self.bride_face_url = bride_face
        self.groom_face_url = groom_face
        self.face_slots = None
        self.caricature = True
        self.has_caricature = True
        self.template = None


def run_injected_animation_test():
    print("=" * 70)
    print("  TEST: INJECTED CHARACTER BODY & 2.5D REVOLVING CAMERA ANIMATION")
    print("=" * 70)

    # 1. Verify source assets exist
    scene1_rel = 'media/video_templates/scene1_royal_arch.jpg'
    scene1_abs = os.path.join(BASE_DIR, scene1_rel)
    body_rel = 'media/characters/couple_royal_vedic.png'
    body_abs = os.path.join(BASE_DIR, body_rel)
    bride_cutout = os.path.join(BASE_DIR, 'media/face_cutouts/bride_1_cutout.png')
    groom_cutout = os.path.join(BASE_DIR, 'media/face_cutouts/groom_1_cutout.png')

    assert os.path.isfile(scene1_abs), f"Missing {scene1_abs}"
    assert os.path.isfile(body_abs), f"Missing {body_abs}"
    assert os.path.isfile(bride_cutout), f"Missing {bride_cutout}"
    assert os.path.isfile(groom_cutout), f"Missing {groom_cutout}"

    print(f"[1] Verified Assets:")
    print(f"    - Empty Background: {scene1_rel}")
    print(f"    - Rigged Couple Body: {body_rel}")
    print(f"    - Bride Face Cutout: {os.path.basename(bride_cutout)}")
    print(f"    - Groom Face Cutout: {os.path.basename(groom_cutout)}")

    # 2. Verify Background Emptiness Detection
    is_empty_scene1 = CharacterLibrary.is_empty_background('/' + scene1_rel)
    is_empty_scene2 = CharacterLibrary.is_empty_background('/media/video_templates/scene2_couple_caricature.jpg')
    print(f"[2] Background Emptiness Classification:")
    print(f"    - scene1_royal_arch.jpg is_empty: {is_empty_scene1} (Expected: True)")
    print(f"    - scene2_couple_caricature.jpg is_empty: {is_empty_scene2} (Expected: False)")
    assert is_empty_scene1 is True, "scene1_royal_arch must be classified as an empty background"
    assert is_empty_scene2 is False, "scene2_couple_caricature must be classified as baked"

    # 3. Create mock project and clip data
    project = MockProject(
        title="Royal Vedic Wedding",
        bride_face='/media/face_cutouts/bride_1_cutout.png',
        groom_face='/media/face_cutouts/groom_1_cutout.png',
    )

    clip_data = {
        'name': 'Scene 1 - Sacred Invocations',
        'image': '/' + scene1_rel,
        'clipDuration': 2,  # 2 seconds
        'motionPreset': 'gentle_sway',
        'particlePreset': 'rose_petals',
        'text': [
            {'name': 'Heading', 'text': '|| Shree Ganeshay Namah ||', 'top': 280, 'left': 540, 'fontSize': 54, 'color': '#ffd700', 'fontFamily': 'Cinzel', 'textAlign': 'center'},
            {'name': 'Couple', 'text': 'Ananya & Rohan', 'top': 420, 'left': 540, 'fontSize': 64, 'color': '#ffffff', 'fontFamily': 'Georgia', 'textAlign': 'center'},
            {'name': 'Sub', 'text': 'Together with their families invite you', 'top': 530, 'left': 540, 'fontSize': 34, 'color': '#fde68a', 'fontFamily': 'Georgia', 'textAlign': 'center'},
        ]
    }

    # 4. Render 2-second animated frame sequence (fps=6 -> 12 frames)
    fps = 6
    duration = 2
    expected_frames = duration * fps
    print(f"[3] Rendering animated scene frames ({duration}s @ {fps}fps = {expected_frames} frames)...")

    frames = VideoInvitationEngine.render_animated_scene_frames(
        clip_data=clip_data,
        project=project,
        is_watermarked=False,
        fps=fps,
    )

    assert len(frames) == expected_frames, f"Expected {expected_frames} frames, got {len(frames)}"
    print(f"    ✔ Successfully rendered {len(frames)} frames of dimensions {frames[0].size}")

    # 5. Verify camera orbit motion between first and last frame
    # Camera orbit causes background pixels to shift/zoom
    f0 = frames[0]
    f_mid = frames[len(frames) // 2]
    f_last = frames[-1]

    # Verify frames are visually distinct (camera orbit + sway + falling petals)
    diff_0_last = sum(abs(a - b) for a, b in zip(f0.getpixel((100, 100)), f_last.getpixel((100, 100))))
    diff_0_mid = sum(abs(a - b) for a, b in zip(f0.getpixel((540, 700)), f_mid.getpixel((540, 700))))
    print(f"[4] Motion Verification:")
    print(f"    - Frame 0 vs Last Frame corner pixel diff: {diff_0_last}")
    print(f"    - Frame 0 vs Mid Frame character center diff: {diff_0_mid}")
    assert f0.tobytes() != f_last.tobytes(), "Frames must be animated and not identical"

    # 6. Save snapshot preview frames
    render_dir = os.path.join(BASE_DIR, 'media/test_renders')
    os.makedirs(render_dir, exist_ok=True)

    f0_path = os.path.join(render_dir, 'test_arch_anim_frame_00.jpg')
    f_mid_path = os.path.join(render_dir, 'test_arch_anim_frame_06.jpg')
    f_last_path = os.path.join(render_dir, 'test_arch_anim_frame_11.jpg')

    f0.save(f0_path, quality=92)
    f_mid.save(f_mid_path, quality=92)
    f_last.save(f_last_path, quality=92)
    print(f"[5] Saved preview frames:")
    print(f"    - {f0_path}")
    print(f"    - {f_mid_path}")
    print(f"    - {f_last_path}")

    # 7. Assemble into 2-second MP4 video
    mp4_path = os.path.join(render_dir, 'test_injected_arch_animation.mp4')
    print(f"[6] Assembling video container to {mp4_path}...")
    VideoInvitationEngine._assemble_video(frames, mp4_path, fps=fps)

    assert os.path.isfile(mp4_path), f"MP4 file missing at {mp4_path}"
    mp4_size = os.path.getsize(mp4_path)
    assert mp4_size > 100000, f"MP4 suspiciously small: {mp4_size} bytes"
    print(f"    ✔ Successfully encoded MP4 video: {mp4_path} ({mp4_size:,} bytes)")

    # 8. Test static composite as well
    print(f"[7] Verifying static render_scene_composite...")
    static_comp = VideoInvitationEngine.render_scene_composite(clip_data, project, is_watermarked=True)
    assert static_comp.size == (1080, 1920)
    static_path = os.path.join(render_dir, 'test_injected_arch_static.jpg')
    static_comp.save(static_path, quality=92)
    print(f"    ✔ Saved static composite to {static_path} ({os.path.getsize(static_path):,} bytes)")

    print("=" * 70)
    print("  ALL INJECTED CHARACTER ANIMATION TESTS PASSED WITH DISTINCTION!")
    print("=" * 70)


if __name__ == '__main__':
    run_injected_animation_test()
