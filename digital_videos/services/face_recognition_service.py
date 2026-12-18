"""
Face Recognition & Automated Head Cutout Extraction Service.

Uses OpenCV's YuNet ONNX deep learning face detector to locate faces,
extract 5-point facial landmarks, level/align head tilt, expand natural margins
(forehead, hair/maang tikka, jawline, ears), and render an anatomical feathered
oval head cutout with transparent alpha channel for wedding card invitations.
"""

import os
import io
import math
import base64
import logging
from pathlib import Path
from typing import Optional, Dict, Tuple, Union, Any

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from django.conf import settings

logger = logging.getLogger(__name__)


class FaceRecognitionService:
    """
    Automated facial detection and anatomical portrait extraction service.
    
    Provides:
    - `detect_face`: Detects face bounding box and 5 landmarks using YuNet ONNX detector,
      with automatic heuristic fallback for non-standard or stylized inputs.
    - `extract_head_cutout`: Extracts aligned, naturally-expanded, smooth-feathered
      head portrait cutouts ready for character composition in digital video invitations.
    """

    _detector = None
    _detector_model_path = None

    @classmethod
    def get_model_path(cls) -> str:
        """Resolves absolute path to face_detection_yunet_2023mar.onnx model."""
        base_dir = getattr(settings, 'BASE_DIR', None) if getattr(settings, 'configured', False) else None
        if base_dir:
            path = os.path.join(str(base_dir), 'digital_videos', 'services', 'models', 'face_detection_yunet_2023mar.onnx')
            if os.path.exists(path):
                return path

        local_path = os.path.join(os.path.dirname(__file__), 'models', 'face_detection_yunet_2023mar.onnx')
        if os.path.exists(local_path):
            return local_path

        raise FileNotFoundError(f"YuNet ONNX face detection model not found at {local_path}")

    @classmethod
    def get_detector(cls, model_path: Optional[str] = None) -> Any:
        """
        Initializes and returns cached cv2.FaceDetectorYN instance.
        """
        resolved_path = model_path or cls.get_model_path()
        if cls._detector is None or cls._detector_model_path != resolved_path:
            cls._detector = cv2.FaceDetectorYN.create(
                str(resolved_path),
                "",
                (320, 320),
                score_threshold=0.6,
                nms_threshold=0.3,
                top_k=5000,
            )
            cls._detector_model_path = resolved_path
            logger.info("Initialized YuNet FaceDetectorYN with model: %s", resolved_path)
        return cls._detector

    @classmethod
    def _load_image(cls, image_input: Any) -> Tuple[Optional[np.ndarray], Optional[Image.Image]]:
        """
        Converts diverse image input types (PIL, ndarray, path, base64, bytes, uploaded file)
        into a BGR OpenCV ndarray and an RGBA PIL Image.
        
        Returns:
            (bgr_cv2, rgba_pil) or (None, None) if invalid.
        """
        if image_input is None:
            return None, None

        pil_img: Optional[Image.Image] = None

        try:
            # 1. PIL Image
            if isinstance(image_input, Image.Image):
                pil_img = image_input

            # 2. NumPy ndarray
            elif isinstance(image_input, np.ndarray):
                if image_input.size == 0:
                    return None, None
                if image_input.ndim == 2:
                    bgr_cv2 = cv2.cvtColor(image_input, cv2.COLOR_GRAY2BGR)
                    rgba_pil = Image.fromarray(cv2.cvtColor(bgr_cv2, cv2.COLOR_BGR2RGBA))
                    return bgr_cv2, rgba_pil
                elif image_input.ndim == 3:
                    channels = image_input.shape[2]
                    if channels == 4:
                        # Assume BGRA or RGBA
                        bgr_cv2 = cv2.cvtColor(image_input, cv2.COLOR_BGRA2BGR)
                        rgba_pil = Image.fromarray(cv2.cvtColor(image_input, cv2.COLOR_BGRA2RGBA))
                        return bgr_cv2, rgba_pil
                    elif channels == 3:
                        # OpenCV BGR by default
                        bgr_cv2 = image_input.copy()
                        rgba_pil = Image.fromarray(cv2.cvtColor(image_input, cv2.COLOR_BGR2RGBA))
                        return bgr_cv2, rgba_pil

            # 3. String (Path or Base64 data URL)
            elif isinstance(image_input, str):
                trimmed = image_input.strip()
                if not trimmed:
                    return None, None

                # Base64 data URI
                if trimmed.startswith('data:image/') or (';base64,' in trimmed):
                    parts = trimmed.split(';base64,')
                    raw_b64 = parts[1] if len(parts) > 1 else parts[0]
                    binary = base64.b64decode(raw_b64)
                    pil_img = Image.open(io.BytesIO(binary))
                elif len(trimmed) > 100 and ('\n' not in trimmed) and (not os.path.exists(trimmed)) and ('/' not in trimmed and '\\' not in trimmed):
                    # Raw Base64 string without data prefix
                    try:
                        binary = base64.b64decode(trimmed)
                        pil_img = Image.open(io.BytesIO(binary))
                    except Exception:
                        pass

                if pil_img is None:
                    # File path
                    if os.path.exists(trimmed) and os.path.isfile(trimmed):
                        pil_img = Image.open(trimmed)
                    else:
                        base_dir = getattr(settings, 'BASE_DIR', '') if getattr(settings, 'configured', False) else ''
                        media_root = getattr(settings, 'MEDIA_ROOT', '') if getattr(settings, 'configured', False) else ''
                        candidate_paths = [
                            os.path.join(str(base_dir), trimmed.lstrip('/\\')),
                            os.path.join(str(media_root), trimmed.replace('/media/', '').lstrip('/\\')),
                        ]
                        for cp in candidate_paths:
                            if cp and os.path.exists(cp) and os.path.isfile(cp):
                                pil_img = Image.open(cp)
                                break

                    if pil_img is None:
                        logger.warning("FaceRecognitionService: Could not resolve image path: %s", trimmed)
                        return None, None

            # 4. Bytes or Bytearray
            elif isinstance(image_input, (bytes, bytearray)):
                pil_img = Image.open(io.BytesIO(image_input))

            # 5. File-like object (e.g. Django UploadedFile)
            elif hasattr(image_input, 'read'):
                content = image_input.read()
                if hasattr(image_input, 'seek'):
                    image_input.seek(0)
                pil_img = Image.open(io.BytesIO(content))

            if pil_img is not None:
                rgba_pil = pil_img.convert('RGBA')
                rgb_pil = pil_img.convert('RGB')
                bgr_cv2 = cv2.cvtColor(np.array(rgb_pil), cv2.COLOR_RGB2BGR)
                return bgr_cv2, rgba_pil

        except Exception as e:
            logger.exception("FaceRecognitionService._load_image error: %s", e)
            return None, None

        return None, None

    @classmethod
    def _heuristic_fallback(cls, bgr_img: np.ndarray, w: int, h: int) -> Dict:
        """
        Robust heuristic fallback when deep learning detector does not find a face:
        Examines upper-central region (upper 50-60%) with skin-tone detection in YCrCb space.
        If skin contour is found, bounds that region; otherwise returns standard upper-central crop.
        """
        reg_x1 = max(0, int(w * 0.15))
        reg_y1 = max(0, int(h * 0.05))
        reg_x2 = min(w, int(w * 0.85))
        reg_y2 = min(h, int(h * 0.60))

        found_skin_bbox = None
        if reg_x2 > reg_x1 and reg_y2 > reg_y1:
            region = bgr_img[reg_y1:reg_y2, reg_x1:reg_x2]
            if region.size > 0:
                ycrcb = cv2.cvtColor(region, cv2.COLOR_BGR2YCrCb)
                cr = ycrcb[:, :, 1]
                cb = ycrcb[:, :, 2]
                skin_mask = (cr >= 133) & (cr <= 173) & (cb >= 77) & (cb <= 127)
                skin_pixels = int(np.sum(skin_mask))
                if skin_pixels >= max(20, int(0.01 * skin_mask.size)):
                    contours, _ = cv2.findContours(skin_mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                    if contours:
                        largest = max(contours, key=cv2.contourArea)
                        if cv2.contourArea(largest) >= 20:
                            bx, by, bw, bh = cv2.boundingRect(largest)
                            found_skin_bbox = (reg_x1 + bx, reg_y1 + by, bw, bh)

        if found_skin_bbox:
            fx, fy, fw, fh = found_skin_bbox
        else:
            fx = max(0, int(w * 0.25))
            fy = max(0, int(h * 0.08))
            fw = max(1, int(w * 0.50))
            fh = max(1, int(h * 0.45))

        # Synthesize 5 facial landmarks for leveling & alignment
        landmarks = {
            'right_eye': (int(fx + 0.32 * fw), int(fy + 0.38 * fh)),
            'left_eye': (int(fx + 0.68 * fw), int(fy + 0.38 * fh)),
            'nose': (int(fx + 0.50 * fw), int(fy + 0.55 * fh)),
            'right_mouth': (int(fx + 0.35 * fw), int(fy + 0.75 * fh)),
            'left_mouth': (int(fx + 0.65 * fw), int(fy + 0.75 * fh)),
        }
        return {
            'bbox': {'x': int(fx), 'y': int(fy), 'w': int(fw), 'h': int(fh)},
            'landmarks': landmarks,
            'confidence': 0.50,
            'detected_by': 'fallback_heuristic',
        }

    @classmethod
    def detect_face(cls, image: Union[Image.Image, np.ndarray, str]) -> Optional[Dict]:
        """
        Detects primary face bounding box and 5 landmark points.
        
        Args:
            image: PIL Image, numpy ndarray, file path string, or base64 string.
            
        Returns:
            Dict containing:
                - 'bbox': {'x': int, 'y': int, 'w': int, 'h': int}
                - 'landmarks': {
                      'right_eye': (x, y),
                      'left_eye': (x, y),
                      'nose': (x, y),
                      'right_mouth': (x, y),
                      'left_mouth': (x, y)
                  }
                - 'confidence': float
                - 'detected_by': 'yunet' or 'fallback_heuristic'
            or None if image cannot be read.
        """
        bgr_img, rgba_pil = cls._load_image(image)
        if bgr_img is None or bgr_img.size == 0:
            return None

        h, w = bgr_img.shape[:2]
        if w < 10 or h < 10:
            return cls._heuristic_fallback(bgr_img, w, h)

        faces = None
        try:
            detector = cls.get_detector()
            detector.setInputSize((w, h))
            ret, faces = detector.detect(bgr_img)
        except Exception as e:
            logger.warning("YuNet detector encountered error: %s; falling back to heuristic.", e)
            faces = None

        if faces is not None and len(faces) > 0:
            # Pick largest/most centered face with confidence >= 0.3
            best_face = None
            best_score = -1.0
            diag = math.hypot(w, h) / 2.0 + 1e-6
            img_cx, img_cy = w / 2.0, h / 2.0

            for f in faces:
                fx, fy, fw, fh = float(f[0]), float(f[1]), float(f[2]), float(f[3])
                conf = float(f[14])
                if conf < 0.3:
                    continue
                fc_x = fx + fw / 2.0
                fc_y = fy + fh / 2.0
                dist = math.hypot(fc_x - img_cx, fc_y - img_cy)
                area = max(0.0, fw * fh)
                # Composite score: area prioritized, center distance penalizes edge cuts
                score = area * (1.0 - 0.4 * (dist / diag)) * conf
                if score > best_score:
                    best_score = score
                    best_face = f

            if best_face is not None:
                fx, fy, fw, fh = best_face[:4]
                return {
                    'bbox': {
                        'x': int(round(fx)),
                        'y': int(round(fy)),
                        'w': int(round(fw)),
                        'h': int(round(fh)),
                    },
                    'landmarks': {
                        'right_eye': (int(round(best_face[4])), int(round(best_face[5]))),
                        'left_eye': (int(round(best_face[6])), int(round(best_face[7]))),
                        'nose': (int(round(best_face[8])), int(round(best_face[9]))),
                        'right_mouth': (int(round(best_face[10])), int(round(best_face[11]))),
                        'left_mouth': (int(round(best_face[12])), int(round(best_face[13]))),
                    },
                    'confidence': float(round(best_face[14], 4)),
                    'detected_by': 'yunet',
                }

        # If no face detected by YuNet, trigger skin-tone / upper-central heuristic fallback
        return cls._heuristic_fallback(bgr_img, w, h)

    @classmethod
    def extract_head_cutout(
        cls,
        image_input: Any,
        output_size: Tuple[int, int] = (400, 450),
        role: str = 'bride'
    ) -> Image.Image:
        """
        Extracts an aligned, naturally-proportioned head portrait with smooth Gaussian
        feathering (radius=8-12px) and a transparent background.
        
        Steps:
        1. Detects face and eye landmarks.
        2. Aligns and levels head tilt based on the angle between left and right eyes.
        3. Expands the bounding box naturally:
           - Upward by 35% of face height (hair, maang tikka, crown).
           - Downward by 25% of face height (jawline, chin, collar).
           - Outward by 20% on each horizontal side (ears, hair volume).
        4. Resizes to `output_size` (default 400x450).
        5. Creates an anatomical head oval mask with smooth Gaussian edge feathering.
        6. Returns an RGBA PIL Image with transparent background.
        """
        bgr_img, rgba_pil = cls._load_image(image_input)
        if rgba_pil is None:
            return Image.new('RGBA', output_size, (0, 0, 0, 0))

        w, h = rgba_pil.size
        detection = cls.detect_face(image_input)
        if detection is None:
            return Image.new('RGBA', output_size, (0, 0, 0, 0))

        re = detection['landmarks']['right_eye']
        le = detection['landmarks']['left_eye']
        bbox = detection['bbox']
        fx, fy, fw, fh = bbox['x'], bbox['y'], bbox['w'], bbox['h']

        # 1. Calculate eye angle for leveling
        dx = float(le[0] - re[0])
        dy = float(le[1] - re[1])
        angle = float(np.degrees(np.arctan2(dy, dx))) if dx != 0 else 0.0
        # Prevent extreme rotations (clamp to [-40, 40] degrees)
        if abs(angle) > 40.0:
            angle = float(np.clip(angle, -40.0, 40.0))

        center = (float((re[0] + le[0]) / 2.0), float((re[1] + le[1]) / 2.0))
        img_rgba = np.array(rgba_pil)

        # 2. Rotate image if angle is significant
        if abs(angle) > 0.5:
            M = cv2.getRotationMatrix2D(center, angle, 1.0)
            rotated_rgba = cv2.warpAffine(
                img_rgba, M, (w, h),
                flags=cv2.INTER_LANCZOS4,
                borderMode=cv2.BORDER_CONSTANT,
                borderValue=(0, 0, 0, 0)
            )
            # Transform bbox corners to find new aligned bounds
            pts = np.array([
                [fx, fy],
                [fx + fw, fy],
                [fx, fy + fh],
                [fx + fw, fy + fh]
            ], dtype=np.float32)
            pts_ones = np.hstack([pts, np.ones((4, 1), dtype=np.float32)])
            rot_pts = pts_ones.dot(M.T)
            min_x = np.min(rot_pts[:, 0])
            max_x = np.max(rot_pts[:, 0])
            min_y = np.min(rot_pts[:, 1])
            max_y = np.max(rot_pts[:, 1])
            rot_x, rot_y = min_x, min_y
            rot_w, rot_h = max(1.0, max_x - min_x), max(1.0, max_y - min_y)
        else:
            rotated_rgba = img_rgba
            rot_x, rot_y = float(fx), float(fy)
            rot_w, rot_h = float(max(1, fw)), float(max(1, fh))

        # 3. Natural Expansion:
        # - Upward by 35% of face height
        # - Downward by 25% of face height
        # - Outward horizontally by 20% on each side
        up_pad = int(round(rot_h * 0.35))
        down_pad = int(round(rot_h * 0.25))
        side_pad = int(round(rot_w * 0.20))

        crop_x1 = int(round(rot_x - side_pad))
        crop_y1 = int(round(rot_y - up_pad))
        crop_x2 = int(round(rot_x + rot_w + side_pad))
        crop_y2 = int(round(rot_y + rot_h + down_pad))

        crop_w = max(1, crop_x2 - crop_x1)
        crop_h = max(1, crop_y2 - crop_y1)

        # 4. Crop with transparent boundary padding
        canvas = np.zeros((crop_h, crop_w, 4), dtype=np.uint8)
        src_x1 = max(0, crop_x1)
        src_y1 = max(0, crop_y1)
        src_x2 = min(w, crop_x2)
        src_y2 = min(h, crop_y2)

        dst_x1 = src_x1 - crop_x1
        dst_y1 = src_y1 - crop_y1
        dst_x2 = dst_x1 + (src_x2 - src_x1)
        dst_y2 = dst_y1 + (src_y2 - src_y1)

        if src_x2 > src_x1 and src_y2 > src_y1:
            canvas[dst_y1:dst_y2, dst_x1:dst_x2] = rotated_rgba[src_y1:src_y2, src_x1:src_x2]

        # 5. Resize to desired output size
        target_w, target_h = output_size
        head_crop_pil = Image.fromarray(canvas, 'RGBA')
        head_resized = head_crop_pil.resize((target_w, target_h), Image.Resampling.LANCZOS)

        # 6. Anatomical Head Oval Mask with Smooth Gaussian Feathering (radius=8-12px)
        cx = target_w / 2.0
        cy = target_h / 2.0
        rx = target_w * 0.44
        ry = target_h * 0.46

        points = []
        for deg in range(360):
            rad = np.radians(deg)
            # sin(rad) > 0 is bottom (jaw/chin), sin(rad) < 0 is top (cranium/hair)
            factor = 1.0 - 0.09 * np.sin(rad)
            px = cx + rx * factor * np.cos(rad)
            py = cy + ry * np.sin(rad)
            points.append((px, py))

        mask = Image.new('L', (target_w, target_h), 0)
        mask_draw = ImageDraw.Draw(mask)
        mask_draw.polygon(points, fill=255)

        # Feather edge using GaussianBlur with radius=10px (within 8-12px specification)
        feathered_mask = mask.filter(ImageFilter.GaussianBlur(radius=10))

        # 7. Combine alpha channel with feathered mask
        r, g, b, a = head_resized.split()
        combined_alpha = ImageChops.multiply(a, feathered_mask)
        head_resized.putalpha(combined_alpha)

        return head_resized
