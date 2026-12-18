import os
import io
import math
import logging
from typing import Optional, Union, Dict, Any, Tuple

import cv2
import numpy as np
from PIL import Image

logger = logging.getLogger(__name__)


class FaceSwapService:
    """
    AI Face Recognition, Landmark Alignment, and Color Grading Engine.
    Aligns source user faces onto destination caricature/character faces
    with eye-to-eye alignment, skin-tone matching in CIE Lab space,
    concealment of cartoon eyes/mouth, and smooth feathered boundary blending.
    """

    MODEL_PATH = os.path.join(os.path.dirname(__file__), 'models', 'face_detection_yunet_2023mar.onnx')
    _detector = None

    # Calibrated character face coordinates for Royal Couple (1080x1920 reference)
    CALIBRATED_TARGETS = {
        'bride': {
            'box': np.array([360, 664, 120, 152], dtype=int),
            're': np.array([391.8, 725.1], dtype=np.float32),  # Right eye
            'le': np.array([449.3, 724.5], dtype=np.float32),  # Left eye
            'nose': np.array([420.0, 755.5], dtype=np.float32), # Nose
            'rm': np.array([398.0, 785.0], dtype=np.float32),   # Right mouth
            'lm': np.array([442.0, 784.0], dtype=np.float32),   # Left mouth
        },
        'groom': {
            'box': np.array([674, 634, 119, 149], dtype=int),
            're': np.array([702.9, 690.2], dtype=np.float32),  # Right eye
            'le': np.array([760.2, 688.9], dtype=np.float32),  # Left eye
            'nose': np.array([730.1, 718.4], dtype=np.float32), # Nose
            'rm': np.array([708.0, 748.0], dtype=np.float32),   # Right mouth
            'lm': np.array([752.0, 747.0], dtype=np.float32),   # Left mouth
        }
    }

    @classmethod
    def _get_detector(cls):
        if cls._detector is None:
            if not os.path.exists(cls.MODEL_PATH):
                raise FileNotFoundError(f"YuNet model file not found at {cls.MODEL_PATH}")
            cls._detector = cv2.FaceDetectorYN.create(
                model=cls.MODEL_PATH,
                config='',
                input_size=(320, 320),
                score_threshold=0.35,
                nms_threshold=0.3,
                top_k=5000
            )
        return cls._detector

    @classmethod
    def detect_landmarks(cls, img_bgr: np.ndarray, region: Optional[Tuple[int, int, int, int]] = None) -> Optional[Dict[str, Any]]:
        """
        Detects face landmarks (right eye, left eye, nose, mouth) in an image.
        If region=(x, y, w, h) is provided, searches within that sub-region.
        """
        detector = cls._get_detector()
        h_full, w_full = img_bgr.shape[:2]

        offset_x, offset_y = 0, 0
        search_img = img_bgr
        if region:
            rx, ry, rw, rh = region
            rx = max(0, min(rx, w_full - 10))
            ry = max(0, min(ry, h_full - 10))
            rw = min(rw, w_full - rx)
            rh = min(rh, h_full - ry)
            search_img = img_bgr[ry:ry+rh, rx:rx+rw]
            offset_x, offset_y = rx, ry

        sh, sw = search_img.shape[:2]
        if sh < 20 or sw < 20:
            return None

        detector.setInputSize((sw, sh))
        _, faces = detector.detect(search_img)

        if faces is None or len(faces) == 0:
            return None

        # Pick highest scoring or largest face
        faces = sorted(faces, key=lambda f: float(f[2] * f[3] * (1.0 + float(f[-1]))), reverse=True)
        best = faces[0]

        box = np.array([
            int(best[0] + offset_x),
            int(best[1] + offset_y),
            int(best[2]),
            int(best[3])
        ], dtype=int)

        re = np.array([float(best[4] + offset_x), float(best[5] + offset_y)], dtype=np.float32)
        le = np.array([float(best[6] + offset_x), float(best[7] + offset_y)], dtype=np.float32)
        nose = np.array([float(best[8] + offset_x), float(best[9] + offset_y)], dtype=np.float32)
        rm = np.array([float(best[10] + offset_x), float(best[11] + offset_y)], dtype=np.float32)
        lm = np.array([float(best[12] + offset_x), float(best[13] + offset_y)], dtype=np.float32)

        return {
            'box': box,
            're': re,
            'le': le,
            'nose': nose,
            'rm': rm,
            'lm': lm,
            'confidence': float(best[-1])
        }

    @classmethod
    def color_transfer_lab(cls, source_bgr: np.ndarray, target_crop_bgr: np.ndarray, strength: float = 0.85) -> np.ndarray:
        """
        Color grades the source face image into the target character's lighting and warmth
        using statistical distribution matching in CIE Lab color space.
        """
        src_lab = cv2.cvtColor(source_bgr, cv2.COLOR_BGR2Lab).astype(np.float32)
        tgt_lab = cv2.cvtColor(target_crop_bgr, cv2.COLOR_BGR2Lab).astype(np.float32)

        src_mean, src_std = np.mean(src_lab.reshape(-1, 3), axis=0), np.std(src_lab.reshape(-1, 3), axis=0) + 1e-5
        tgt_mean, tgt_std = np.mean(tgt_lab.reshape(-1, 3), axis=0), np.std(tgt_lab.reshape(-1, 3), axis=0) + 1e-5

        res_lab = np.zeros_like(src_lab)
        for c in range(3):
            # Scale and shift color channels
            norm = (src_lab[:, :, c] - src_mean[c]) * (tgt_std[c] / src_std[c]) + tgt_mean[c]
            # Blend with original for natural look
            res_lab[:, :, c] = norm * strength + src_lab[:, :, c] * (1.0 - strength)

        res_lab = np.clip(res_lab, 0, 255).astype(np.uint8)
        return cv2.cvtColor(res_lab, cv2.COLOR_Lab2BGR)

    @classmethod
    def swap_single_face(
        cls,
        canvas_bgr: np.ndarray,
        user_source: Union[str, Image.Image, np.ndarray],
        role: str = 'bride',
        target_info: Optional[Dict[str, Any]] = None
    ) -> np.ndarray:
        """
        Swaps a single user face onto the canvas at the designated character location.
        """
        h_canv, w_canv = canvas_bgr.shape[:2]

        # 1. Load user image
        user_bgr = None
        if isinstance(user_source, np.ndarray):
            if len(user_source.shape) == 3 and user_source.shape[2] == 4:
                user_bgr = cv2.cvtColor(user_source, cv2.COLOR_BGRA2BGR)
            else:
                user_bgr = user_source.copy()
        elif isinstance(user_source, Image.Image):
            rgb = user_source.convert('RGB')
            user_bgr = cv2.cvtColor(np.array(rgb), cv2.COLOR_RGB2BGR)
        elif isinstance(user_source, str) and user_source.strip():
            src_path = user_source.strip()
            # Strip localhost / media prefix
            if src_path.startswith('http://') or src_path.startswith('https://'):
                src_path = '/' + '/'.join(src_path.split('/')[3:])
            if src_path.startswith('/'):
                src_path = src_path[1:]
            if os.path.exists(src_path):
                img = cv2.imread(src_path, cv2.IMREAD_UNCHANGED)
                if img is not None:
                    if len(img.shape) == 3 and img.shape[2] == 4:
                        user_bgr = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
                    else:
                        user_bgr = img

        if user_bgr is None:
            logger.warning(f"[FaceSwapService] Could not load user image for role {role}")
            return canvas_bgr

        # 2. Detect landmarks on user face
        user_lm = cls.detect_landmarks(user_bgr)
        if user_lm is None:
            # Fallback heuristic: assume face is centered
            uh, uw = user_bgr.shape[:2]
            user_lm = {
                'box': np.array([int(uw*0.25), int(uh*0.2), int(uw*0.5), int(uh*0.6)], dtype=int),
                're': np.array([uw*0.38, uh*0.42], dtype=np.float32),
                'le': np.array([uw*0.62, uh*0.42], dtype=np.float32),
                'nose': np.array([uw*0.5, uh*0.54], dtype=np.float32),
                'rm': np.array([uw*0.4, uh*0.68], dtype=np.float32),
                'lm': np.array([uw*0.6, uh*0.68], dtype=np.float32),
            }

        # 3. Locate target character landmarks
        role_key = 'bride' if 'bride' in role.lower() else 'groom'
        tgt_lm = target_info

        if tgt_lm is None:
            # Search on canvas in expected region
            search_region = (280, 580, 260, 300) if role_key == 'bride' else (600, 560, 260, 300)
            scale_x = w_canv / 1080.0
            scale_y = h_canv / 1920.0
            scaled_region = (
                int(search_region[0] * scale_x),
                int(search_region[1] * scale_y),
                int(search_region[2] * scale_x),
                int(search_region[3] * scale_y),
            )
            detected_tgt = cls.detect_landmarks(canvas_bgr, region=scaled_region)
            if detected_tgt and detected_tgt.get('confidence', 0) > 0.4:
                tgt_lm = detected_tgt
            else:
                # Use calibrated fallback scaled to canvas
                calib = cls.CALIBRATED_TARGETS[role_key]
                tgt_lm = {
                    'box': (calib['box'] * [scale_x, scale_y, scale_x, scale_y]).astype(int),
                    're': (calib['re'] * [scale_x, scale_y]).astype(np.float32),
                    'le': (calib['le'] * [scale_x, scale_y]).astype(np.float32),
                    'nose': (calib['nose'] * [scale_x, scale_y]).astype(np.float32),
                    'rm': (calib['rm'] * [scale_x, scale_y]).astype(np.float32),
                    'lm': (calib['lm'] * [scale_x, scale_y]).astype(np.float32),
                }

        # 4. Compute Affine Similarity transform using eye and nose landmarks
        src_pts = np.array([user_lm['re'], user_lm['le'], user_lm['nose']], dtype=np.float32)
        dst_pts = np.array([tgt_lm['re'], tgt_lm['le'], tgt_lm['nose']], dtype=np.float32)

        M, _ = cv2.estimateAffinePartial2D(src_pts, dst_pts)
        if M is None:
            logger.warning(f"[FaceSwapService] Could not estimate affine transform for {role}")
            return canvas_bgr

        # 5. Color Transfer (match character lighting and skin warmth)
        bx, by, bw, bh = tgt_lm['box']
        bx = max(0, min(bx, w_canv - 10))
        by = max(0, min(by, h_canv - 10))
        bw = max(10, min(bw, w_canv - bx))
        bh = max(10, min(bh, h_canv - by))
        tgt_crop = canvas_bgr[by:by+bh, bx:bx+bw]

        user_color_matched = cls.color_transfer_lab(user_bgr, tgt_crop, strength=0.85)

        # 6. Warp color-matched user face directly onto full-resolution canvas
        warped_user = cv2.warpAffine(user_color_matched, M, (w_canv, h_canv), flags=cv2.INTER_LANCZOS4)

        # 7. Create facial elliptical mask in user source space, centered on face
        uh, uw = user_bgr.shape[:2]
        ubx, uby, ubw, ubh = user_lm['box']
        face_mask = np.zeros((uh, uw), dtype=np.uint8)
        face_center = (int(ubx + ubw / 2), int(uby + ubh * 0.48))
        radius_x = int(ubw * 0.52)
        radius_y = int(ubh * 0.62)
        cv2.ellipse(face_mask, face_center, (radius_x, radius_y), 0, 0, 360, 255, -1)

        # Warp mask to destination space
        warped_mask = cv2.warpAffine(face_mask, M, (w_canv, h_canv), flags=cv2.INTER_LANCZOS4)

        # Smooth Gaussian feathering on warped mask
        blur_k = max(9, int(bw * 0.2) | 1)
        feathered_mask = cv2.GaussianBlur(warped_mask, (blur_k, blur_k), 0)

        # 8. Conceal cartoon features: gently paint over cartoon eyes/mouth
        tgt_center = (int(bx + bw / 2), int(by + bh * 0.52))
        inpaint_mask = np.zeros((h_canv, w_canv), dtype=np.uint8)
        cv2.ellipse(inpaint_mask, tgt_center, (int(bw * 0.45), int(bh * 0.48)), 0, 0, 360, 255, -1)
        skin_color = cv2.mean(tgt_crop)[:3]

        blanked_target = canvas_bgr.copy()
        # Soft-blend skin tone over cartoon features so no cartoon eyes can peek out
        inpaint_feathered = cv2.GaussianBlur(inpaint_mask, (19, 19), 0).astype(np.float32) / 255.0
        inpaint_layer = np.full_like(canvas_bgr, skin_color, dtype=np.uint8)
        blanked_target = (
            inpaint_layer.astype(np.float32) * (inpaint_feathered[:, :, np.newaxis] * 0.7) +
            blanked_target.astype(np.float32) * (1.0 - inpaint_feathered[:, :, np.newaxis] * 0.7)
        ).astype(np.uint8)

        # 9. Blend the warped, color-matched user face onto target
        alpha = (feathered_mask.astype(np.float32) / 255.0)[:, :, np.newaxis]
        result = (warped_user.astype(np.float32) * alpha + blanked_target.astype(np.float32) * (1.0 - alpha)).astype(np.uint8)

        return result

    @classmethod
    def swap_faces_on_canvas(
        cls,
        canvas: Union[np.ndarray, Image.Image],
        bride_source: Optional[Union[str, Image.Image, np.ndarray]] = None,
        groom_source: Optional[Union[str, Image.Image, np.ndarray]] = None,
    ) -> Union[np.ndarray, Image.Image]:
        """
        Master method: swaps both bride and groom faces onto the canvas.
        Returns the same type (PIL.Image.Image or np.ndarray) as input.
        """
        was_pil = isinstance(canvas, Image.Image)
        orig_mode = canvas.mode if was_pil else None
        orig_alpha = None
        if was_pil:
            if orig_mode == 'RGBA':
                orig_alpha = canvas.split()[3]
            canvas_rgb = canvas.convert('RGB')
            canvas_bgr = cv2.cvtColor(np.array(canvas_rgb), cv2.COLOR_RGB2BGR)
        else:
            canvas_bgr = canvas.copy()

        # Swap Bride
        if bride_source:
            canvas_bgr = cls.swap_single_face(canvas_bgr, bride_source, role='bride')

        # Swap Groom
        if groom_source:
            canvas_bgr = cls.swap_single_face(canvas_bgr, groom_source, role='groom')

        if was_pil:
            rgb_res = cv2.cvtColor(canvas_bgr, cv2.COLOR_BGR2RGB)
            result_img = Image.fromarray(rgb_res)
            if orig_mode == 'RGBA' and orig_alpha is not None:
                r, g, b = result_img.split()
                return Image.merge('RGBA', (r, g, b, orig_alpha))
            return result_img
        return canvas_bgr
