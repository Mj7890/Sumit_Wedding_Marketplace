"""
Verification test script for Indian Wedding Character Library face docking
and background compositing service.
"""

import os
import sys
from pathlib import Path

# Add project root to sys.path
BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(BASE_DIR))

from PIL import Image
from digital_videos.services.character_library import CharacterLibrary


def run_docking_test():
    print("=" * 65)
    print("  INDIAN WEDDING CHARACTER DOCKING & COMPOSITING VERIFICATION")
    print("=" * 65)

    # 1. Preset retrieval
    body_config = CharacterLibrary.get_couple_body('royal_vedic')
    print(f"[1] Retrieved preset '{body_config['name']}'")
    print(f"    Body file: {body_config['file']}")
    print(f"    Bride socket: {body_config['bride_socket']}")
    print(f"    Groom socket: {body_config['groom_socket']}")

    body_path = os.path.join(BASE_DIR, body_config['file'])
    assert os.path.isfile(body_path), f"Body file missing at {body_path}"

    # 2. Face cutouts
    bride_cutout_path = os.path.join(BASE_DIR, 'media/face_cutouts/bride_1_cutout.png')
    groom_cutout_path = os.path.join(BASE_DIR, 'media/face_cutouts/groom_1_cutout.png')
    assert os.path.isfile(bride_cutout_path), f"Bride cutout missing at {bride_cutout_path}"
    assert os.path.isfile(groom_cutout_path), f"Groom cutout missing at {groom_cutout_path}"

    print(f"[2] Using face cutouts:")
    print(f"    Bride: {bride_cutout_path}")
    print(f"    Groom: {groom_cutout_path}")

    # 3. Dock faces onto body
    print("[3] Docking faces onto couple body with soft neck/collar blending...")
    docked_couple = CharacterLibrary.dock_faces_onto_body(
        body_image=body_path,
        bride_head=bride_cutout_path,
        groom_head=groom_cutout_path,
        config=body_config,
    )
    assert isinstance(docked_couple, Image.Image), "dock_faces_onto_body must return a PIL Image"
    assert docked_couple.mode == 'RGBA', f"Expected RGBA, got {docked_couple.mode}"
    assert docked_couple.size == (1080, 1920), f"Expected (1080, 1920), got {docked_couple.size}"
    print(f"    ✔ Docked couple created: {docked_couple.size}, mode: {docked_couple.mode}")

    # Ensure test renders directory exists
    render_dir = os.path.join(BASE_DIR, 'media/test_renders')
    os.makedirs(render_dir, exist_ok=True)

    # 4. Composite onto scene1_royal_arch.jpg
    scene1_path = os.path.join(BASE_DIR, 'media/video_templates/scene1_royal_arch.jpg')
    assert os.path.isfile(scene1_path), f"scene1_royal_arch.jpg missing at {scene1_path}"

    print(f"[4] Compositing couple onto Scene 1 Royal Arch ({scene1_path})...")
    comp_scene1 = CharacterLibrary.composite_couple_on_background(
        background=scene1_path,
        couple_image=docked_couple,
        position=(0, 0),
        scale=1.0,
    )
    out1_path = os.path.join(render_dir, 'test_injected_couple_scene1.jpg')
    comp_scene1.convert('RGB').save(out1_path, 'JPEG', quality=95)
    assert os.path.isfile(out1_path), f"Output render missing at {out1_path}"
    assert os.path.getsize(out1_path) > 50000, "Render output suspiciously small"
    print(f"    ✔ Saved: {out1_path} ({os.path.getsize(out1_path):,} bytes, size: {comp_scene1.size})")

    # 5. Composite onto scene4_royal_mandap.jpg
    scene4_path = os.path.join(BASE_DIR, 'media/video_templates/scene4_royal_mandap.jpg')
    assert os.path.isfile(scene4_path), f"scene4_royal_mandap.jpg missing at {scene4_path}"

    print(f"[5] Compositing couple onto Scene 4 Royal Mandap ({scene4_path})...")
    comp_scene4 = CharacterLibrary.composite_couple_on_background(
        background=scene4_path,
        couple_image=docked_couple,
        position=(0, 0),
        scale=1.0,
    )
    out2_path = os.path.join(render_dir, 'test_injected_couple_mandap.jpg')
    comp_scene4.convert('RGB').save(out2_path, 'JPEG', quality=95)
    assert os.path.isfile(out2_path), f"Output render missing at {out2_path}"
    assert os.path.getsize(out2_path) > 50000, "Render output suspiciously small"
    print(f"    ✔ Saved: {out2_path} ({os.path.getsize(out2_path):,} bytes, size: {comp_scene4.size})")

    print("\n" + "=" * 65)
    print("  ALL CHARACTER DOCKING & COMPOSITING TESTS PASSED SUCCESSFULLY!")
    print("=" * 65)


if __name__ == '__main__':
    run_docking_test()
