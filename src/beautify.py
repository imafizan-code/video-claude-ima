"""Light face retouch for talking-head clips: soft skin smoothing + a sheer lip tint.

Uses MediaPipe Face Landmarker (VIDEO mode). Landmarks are smoothed across frames so the
masks don't flicker.
"""
import numpy as np
import cv2
import mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions

LIPS_OUTER = [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 409, 270, 269, 267, 0, 37, 39, 40, 185]
LIPS_INNER = [78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308, 415, 310, 311, 312, 13, 82, 81, 80, 191]
FACE_OVAL = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152,
             148, 176, 149, 150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109]
EYE_L = [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246]
EYE_R = [263, 249, 390, 373, 374, 380, 381, 382, 362, 398, 384, 385, 386, 387, 388, 466]
BROW_L = [70, 63, 105, 66, 107, 55, 65, 52, 53, 46]
BROW_R = [300, 293, 334, 296, 336, 285, 295, 282, 283, 276]


class Beautifier:
    def __init__(self, model_path, lip_rgb=(214, 92, 112), lip_alpha=0.38, smooth=0.55, teeth=0.0):
        opts = vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=model_path),
                                            running_mode=vision.RunningMode.VIDEO, num_faces=1)
        self.det = vision.FaceLandmarker.create_from_options(opts)
        self.lip = np.array(lip_rgb, np.float32) / 255.0
        self.lip_alpha, self.smooth, self.teeth = lip_alpha, smooth, teeth
        self.prev = None
        self.ts = 0

    def reset(self):
        self.prev = None

    def __call__(self, rgb):
        """rgb: HxWx3 uint8 numpy array. Returns retouched copy."""
        h, w = rgb.shape[:2]
        self.ts += 34
        small = cv2.resize(rgb, (w // 2, h // 2))
        res = self.det.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=small), self.ts)
        if not res.face_landmarks:
            self.prev = None
            return rgb
        pts = np.array([(p.x * w, p.y * h) for p in res.face_landmarks[0]], np.float32)
        if self.prev is not None and np.abs(pts - self.prev).mean() < 25:
            pts = 0.6 * self.prev + 0.4 * pts          # temporal smoothing
        self.prev = pts
        P = lambda idx: pts[idx].astype(np.int32)

        x0, y0 = np.maximum(pts.min(0) - 60, 0).astype(int)
        x1, y1 = np.minimum(pts.max(0) + 60, (w, h)).astype(int)
        crop = rgb[y0:y1, x0:x1].astype(np.float32)
        off = np.array([x0, y0], np.int32)
        fw = max(8, int((x1 - x0) * 0.025)) | 1

        # ---- skin: face oval minus eyes, brows and mouth
        skin = np.zeros(crop.shape[:2], np.float32)
        cv2.fillPoly(skin, [P(FACE_OVAL) - off], 1.0)
        for part in (EYE_L, EYE_R, BROW_L, BROW_R, LIPS_OUTER):
            hole = np.zeros_like(skin)
            cv2.fillPoly(hole, [P(part) - off], 1.0)
            hole = cv2.dilate(hole, np.ones((fw, fw), np.uint8))
            skin *= 1 - hole
        skin = cv2.GaussianBlur(skin, (0, 0), fw)[..., None]
        sm = cv2.bilateralFilter(crop.astype(np.uint8), 0, 28, max(4, fw // 2)).astype(np.float32)
        sm = cv2.GaussianBlur(sm, (0, 0), 1.2) * 0.7 + sm * 0.3
        glow = np.clip(sm * 1.04 + 3, 0, 255)               # a touch brighter
        out = crop * (1 - skin * self.smooth) + glow * skin * self.smooth

        # ---- lips: outer minus inner (teeth stay white)
        if self.lip_alpha > 0:
            lips = np.zeros(crop.shape[:2], np.float32)
            cv2.fillPoly(lips, [P(LIPS_OUTER) - off], 1.0)
            cv2.fillPoly(lips, [P(LIPS_INNER) - off], 0.0)
            lips = cv2.GaussianBlur(lips, (0, 0), max(2, fw // 4))[..., None]
            lum = out.mean(axis=2, keepdims=True) / 255.0
            tint = np.clip((0.35 + 0.9 * lum) * self.lip * 255, 0, 255)   # keeps lip texture
            out = out * (1 - lips * self.lip_alpha) + tint * lips * self.lip_alpha

        # ---- teeth: inside the mouth, the bright low-saturation pixels -> less yellow, a bit brighter
        if self.teeth > 0:
            mouth = np.zeros(crop.shape[:2], np.uint8)
            cv2.fillPoly(mouth, [P(LIPS_INNER) - off], 1)
            if mouth.sum() > 30:
                hsv = cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
                v, sat = hsv[..., 2], hsv[..., 1]
                inside = mouth > 0
                vth = np.percentile(v[inside], 45)
                tm = (inside & (v > vth) & (sat < 150)).astype(np.float32)
                tm = cv2.GaussianBlur(tm, (0, 0), 1.5) * cv2.GaussianBlur(mouth.astype(np.float32), (0, 0), 1.0)
                k = (tm * self.teeth)[..., None]
                gray = out.mean(axis=2, keepdims=True)
                white = np.clip((out * 0.35 + gray * 0.65) * 1.12 + 8, 0, 255)
                out = out * (1 - k) + white * k

        o = rgb.copy()
        o[y0:y1, x0:x1] = np.clip(out, 0, 255).astype(np.uint8)
        return o
