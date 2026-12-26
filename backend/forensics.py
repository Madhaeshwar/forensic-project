"""
ForenShield - Forensic Analysis Module
Performs pixel-level forensic analysis on images to detect manipulations

Includes:
- Error Level Analysis (ELA)
- Noise inconsistency detection
- Color distribution analysis
- Face detection and landmark analysis
- Texture inconsistency detection
"""

import cv2
import numpy as np
from PIL import Image
import logging
import os
import tempfile
from scipy import signal, fftpack
from sklearn.preprocessing import StandardScaler

logger = logging.getLogger(__name__)
_FACE_CASCADE = None
_FACE_DETECTION_CACHE = {}

def _get_face_cascade():
    """Load OpenCV's face detector once instead of recreating it per module."""
    global _FACE_CASCADE
    if _FACE_CASCADE is None:
        _FACE_CASCADE = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
    return _FACE_CASCADE

def _detect_faces_for_path(image_path, img=None):
    """
    Detect faces once per image and reuse the result across forensic modules.

    The image is scaled down only for detection speed, then coordinates are
    mapped back to the original image size for accurate region analysis.
    """
    try:
        cache_key = (os.path.abspath(image_path), os.path.getmtime(image_path))
        if cache_key in _FACE_DETECTION_CACHE:
            return _FACE_DETECTION_CACHE[cache_key].copy()

        if img is None:
            img = cv2.imread(image_path)
        if img is None:
            return np.empty((0, 4), dtype=np.int32)

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        h, w = gray.shape[:2]
        max_dim = max(h, w)
        scale = 1.0
        detect_gray = gray
        if max_dim > 640:
            scale = 640.0 / max_dim
            detect_gray = cv2.resize(gray, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)

        detect_gray = cv2.equalizeHist(detect_gray)
        faces = _get_face_cascade().detectMultiScale(
            detect_gray,
            scaleFactor=1.2,
            minNeighbors=5,
            minSize=(32, 32)
        )

        if scale != 1.0 and len(faces) > 0:
            faces = np.array([[int(x / scale), int(y / scale), int(fw / scale), int(fh / scale)] for x, y, fw, fh in faces], dtype=np.int32)

        # Keep cache small.
        if len(_FACE_DETECTION_CACHE) > 20:
            _FACE_DETECTION_CACHE.clear()
        _FACE_DETECTION_CACHE[cache_key] = np.array(faces, dtype=np.int32)
        return _FACE_DETECTION_CACHE[cache_key].copy()
    except Exception as e:
        logger.warning(f"Fast face detection failed: {str(e)}")
        return np.empty((0, 4), dtype=np.int32)

# ============================================================================
# ERROR LEVEL ANALYSIS (ELA)
# ============================================================================

def perform_ela(image_path, quality=90):
    """
    Perform Error Level Analysis (ELA)
    
    ELA works by re-compressing the image at a known quality level
    and comparing the difference with the original. Areas that have
    been edited show significantly different compression signatures.
    
    Parameters:
    - image_path: Path to image
    - quality: JPEG quality for re-compression
    
    Returns:
    - ela_array: ELA heatmap
    - ela_score: Anomaly score (0-1)
    """
    try:
        # Load original image
        original = Image.open(image_path).convert('RGB')
        
        # Save as JPEG at specified quality. Use a portable temp file so this
        # works on Windows as well as Linux/macOS.
        with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as tmp:
            temp_path = tmp.name
        original.save(temp_path, 'JPEG', quality=quality)
        recompressed = Image.open(temp_path).convert('RGB')
        os.remove(temp_path)
        
        # Convert to numpy arrays
        original_array = np.array(original, dtype=np.float32)
        recompressed_array = np.array(recompressed, dtype=np.float32)
        
        # Calculate difference
        ela_array = np.abs(original_array - recompressed_array)
        
        # Normalize to 0-255 range
        max_diff = np.max(ela_array)
        if max_diff > 0:
            ela_array = (ela_array * 255 / max_diff).astype(np.uint8)
        else:
            ela_array = np.zeros_like(ela_array, dtype=np.uint8)
        
        # Calculate anomaly score
        ela_score = np.mean(ela_array) / 255.0
        
        logger.info(f"ELA analysis complete. Score: {ela_score:.3f}")
        
        return {
            'ela_heatmap': ela_array,
            'ela_score': float(ela_score),
            'ela_detected': bool(ela_score > 0.1)  # Threshold
        }
    
    except Exception as e:
        logger.error(f"ELA analysis failed: {str(e)}")
        return {
            'ela_heatmap': None,
            'ela_score': 0.0,
            'ela_detected': False,
            'error': str(e)
        }

# ============================================================================
# NOISE ANALYSIS
# ============================================================================

def analyze_noise_consistency(image_path):
    """
    Analyze noise consistency across the image
    
    Manipulated regions often have different noise patterns than
    authentic regions. This detects such inconsistencies.
    
    Parameters:
    - image_path: Path to image
    
    Returns:
    - noise_score: Inconsistency score (0-1)
    - anomalies: List of anomalous regions
    """
    try:
        # Load image in grayscale
        img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
        if img is None:
            raise ValueError("Could not load image")
        
        # Apply Laplacian filter to detect edges
        laplacian = cv2.Laplacian(img, cv2.CV_64F)
        
        # Calculate local variance
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))
        variance = cv2.morphologyEx(laplacian**2, cv2.MORPH_GRADIENT, kernel)
        
        # Normalize variance
        variance_norm = (variance - np.min(variance)) / (np.max(variance) - np.min(variance) + 1e-6)
        
        # Find anomalous regions (high variance)
        anomaly_threshold = np.mean(variance_norm) + np.std(variance_norm)
        anomalies = (variance_norm > anomaly_threshold).astype(int)
        
        # Calculate consistency score
        noise_score = np.mean(anomalies)
        
        logger.info(f"Noise analysis complete. Inconsistency score: {noise_score:.3f}")
        
        return {
            'noise_score': float(noise_score),
            'noise_inconsistency': bool(noise_score > 0.15),
            'anomaly_regions': anomalies,
            'variance_map': variance_norm
        }
    
    except Exception as e:
        logger.error(f"Noise analysis failed: {str(e)}")
        return {
            'noise_score': 0.0,
            'noise_inconsistency': False,
            'error': str(e)
        }

# ============================================================================
# COLOR DISTRIBUTION ANALYSIS
# ============================================================================

def analyze_color_distribution(image_path):
    """
    Analyze color distribution for anomalies
    
    Different editing tools and AI manipulations can introduce
    color distribution inconsistencies.
    
    Parameters:
    - image_path: Path to image
    
    Returns:
    - color_score: Anomaly score (0-1)
    - channel_analysis: Per-channel statistics
    """
    try:
        # Load image in BGR
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError("Could not load image")
        
        # Split into channels
        channels = cv2.split(img)
        channel_names = ['Blue', 'Green', 'Red']
        
        channel_analysis = {}
        anomaly_scores = []
        
        for i, (channel, name) in enumerate(zip(channels, channel_names)):
            # Calculate histogram
            hist = cv2.calcHist([channel], [0], None, [256], [0, 256])
            hist = hist.flatten() / hist.sum()  # Normalize
            
            # Calculate entropy
            entropy = -np.sum(hist[hist > 0] * np.log2(hist[hist > 0]))
            
            # Calculate skewness and kurtosis
            mean = np.mean(channel)
            std = np.std(channel)
            
            channel_analysis[name] = {
                'entropy': float(entropy),
                'mean': float(mean),
                'std': float(std),
                'min': int(np.min(channel)),
                'max': int(np.max(channel))
            }
            
            # Anomaly score based on entropy
            anomaly_scores.append(abs(entropy - 7.5) / 3.0)  # Normalized
        
        # Average anomaly score
        color_score = np.mean(anomaly_scores)
        
        logger.info(f"Color analysis complete. Anomaly score: {color_score:.3f}")
        
        return {
            'color_score': float(min(color_score, 1.0)),
            'color_anomaly': bool(color_score > 0.4),
            'channel_analysis': channel_analysis
        }
    
    except Exception as e:
        logger.error(f"Color analysis failed: {str(e)}")
        return {
            'color_score': 0.0,
            'color_anomaly': False,
            'error': str(e)
        }

# ============================================================================
# ABNORMAL PIXEL DISTRIBUTION ANALYSIS
# ============================================================================

def analyze_abnormal_pixels(image_path):
    """
    Detect abnormal pixel numbers/distribution.

    This module checks whether the detected face contains abnormal pixel values:
    over-saturated/under-saturated pixels, unusually flat edited patches, and
    block-level brightness/color outliers. These can appear after face editing,
    artificial smoothing, jaw recoloring, pasted face regions, or local retouching.
    """
    try:
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError("Could not load image")

        gray_full = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        faces = _detect_faces_for_path(image_path, img)

        if len(faces) == 0:
            return {
                'detected': False,
                'score': 0.0,
                'face_detected': False,
                'abnormal_blocks': [],
                'issue': 'No face detected for abnormal face pixel analysis'
            }

        fx, fy, fw, fh = max(faces, key=lambda rect: rect[2] * rect[3])
        # Crop the inner face to reduce hair/background influence.
        ix1 = fx + int(fw * 0.12)
        ix2 = fx + int(fw * 0.88)
        iy1 = fy + int(fh * 0.10)
        iy2 = fy + int(fh * 0.96)
        face_img = img[iy1:iy2, ix1:ix2]
        gray = gray_full[iy1:iy2, ix1:ix2]

        img_float = face_img.astype(np.float32)
        h, w = gray.shape[:2]

        dark_ratio = float(np.mean(gray <= 4))
        bright_ratio = float(np.mean(gray >= 251))

        block_size = 32
        block_stats = []
        abnormal_blocks = []
        for y in range(0, h - block_size + 1, block_size):
            for x in range(0, w - block_size + 1, block_size):
                block = img_float[y:y + block_size, x:x + block_size]
                gray_block = gray[y:y + block_size, x:x + block_size]
                means = np.mean(block, axis=(0, 1))
                std = float(np.std(gray_block))
                saturation = float(np.mean((gray_block <= 4) | (gray_block >= 251)))
                block_stats.append({
                    'x': int(x),
                    'y': int(y),
                    'mean_b': float(means[0]),
                    'mean_g': float(means[1]),
                    'mean_r': float(means[2]),
                    'std': std,
                    'saturation': saturation
                })

        if not block_stats:
            return {
                'detected': False,
                'score': 0.0,
                'dark_ratio': dark_ratio,
                'bright_ratio': bright_ratio,
                'abnormal_blocks': []
            }

        mean_vectors = np.array([[b['mean_b'], b['mean_g'], b['mean_r']] for b in block_stats])
        std_values = np.array([b['std'] for b in block_stats])
        sat_values = np.array([b['saturation'] for b in block_stats])

        global_mean = np.mean(mean_vectors, axis=0)
        global_std = np.std(mean_vectors, axis=0) + 1e-6
        color_z = np.max(np.abs((mean_vectors - global_mean) / global_std), axis=1)

        flat_threshold = max(2.0, np.percentile(std_values, 10) * 0.45)
        saturation_threshold = max(0.08, np.mean(sat_values) + (2.5 * np.std(sat_values)))

        for idx, b in enumerate(block_stats):
            is_color_outlier = color_z[idx] > 3.2
            is_flat_patch = std_values[idx] < flat_threshold
            is_saturated_patch = sat_values[idx] > saturation_threshold
            if is_color_outlier or is_flat_patch or is_saturated_patch:
                abnormal_blocks.append({
                    'x': int(ix1 + b['x']),
                    'y': int(iy1 + b['y']),
                    'color_z': float(color_z[idx]),
                    'std': float(std_values[idx]),
                    'saturation': float(sat_values[idx]),
                    'reason': (
                        'color_outlier' if is_color_outlier else
                        'flat_patch' if is_flat_patch else
                        'saturated_patch'
                    )
                })

        abnormal_ratio = len(abnormal_blocks) / max(len(block_stats), 1)
        saturation_score = min((dark_ratio + bright_ratio) / 0.08, 1.0)
        outlier_score = min(abnormal_ratio / 0.12, 1.0)
        max_color_z_score = min(float(np.max(color_z)) / 6.0, 1.0)
        score = float((outlier_score * 0.50) + (saturation_score * 0.25) + (max_color_z_score * 0.25))

        return {
            'detected': bool(score >= 0.55),
            'score': score,
            'face_detected': True,
            'face_box': {
                'x': int(fx),
                'y': int(fy),
                'width': int(fw),
                'height': int(fh)
            },
            'abnormal_ratio': float(abnormal_ratio),
            'dark_ratio': dark_ratio,
            'bright_ratio': bright_ratio,
            'max_color_z': float(np.max(color_z)),
            'flat_threshold': float(flat_threshold),
            'abnormal_blocks': abnormal_blocks[:20]
        }

    except Exception as e:
        logger.error(f"Abnormal pixel analysis failed: {str(e)}")
        return {
            'detected': False,
            'score': 0.0,
            'abnormal_blocks': [],
            'error': str(e)
        }

# ============================================================================
# FACE DETECTION & LANDMARK ANALYSIS
# ============================================================================

def detect_face_landmarks(image_path):
    """
    Detect faces and facial landmarks
    
    Used to identify suspicious regions on faces (AI manipulation)
    
    Parameters:
    - image_path: Path to image
    
    Returns:
    - faces: List of detected faces
    - landmarks: Facial landmarks
    """
    try:
        # Load image
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError("Could not load image")
        
        # Detect faces
        faces = _detect_faces_for_path(image_path, img)
        
        landmarks = []
        if len(faces) > 0:
            for (x, y, w, h) in faces:
                landmarks.append({
                    'x': int(x),
                    'y': int(y),
                    'width': int(w),
                    'height': int(h),
                    'area': int(w * h)
                })
        
        logger.info(f"Face detection complete. Found {len(faces)} faces")
        
        return {
            'face_count': len(faces),
            'face_landmarks': landmarks,
            'faces_detected': len(faces) > 0
        }
    
    except Exception as e:
        logger.error(f"Face detection failed: {str(e)}")
        return {
            'face_count': 0,
            'face_landmarks': [],
            'error': str(e)
        }

# ============================================================================
# FACE REGION PIXEL CONSISTENCY ANALYSIS
# ============================================================================

def analyze_face_region_consistency(image_path):
    """
    Compare upper, middle, jaw, and lower-face regions.

    This detects cases where a face has been locally edited: jaw color differs
    from cheeks/forehead, lower face texture differs, or noise changes between
    facial regions. It is useful for face color edits, jaw edits, pasted lower
    face, and partial morphing.
    """
    try:
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError("Could not load image")

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        faces = _detect_faces_for_path(image_path, img)

        if len(faces) == 0:
            return {
                'detected': False,
                'score': 0.0,
                'regions': {},
                'issue': 'No face detected for region consistency analysis'
            }

        # Analyze the largest face.
        x, y, w, h = max(faces, key=lambda rect: rect[2] * rect[3])
        face = img[y:y + h, x:x + w]
        face_lab = cv2.cvtColor(face, cv2.COLOR_BGR2LAB)
        face_gray = cv2.cvtColor(face, cv2.COLOR_BGR2GRAY)

        region_defs = {
            'upper_face': (0.12, 0.34, 0.18, 0.82),
            'middle_face': (0.34, 0.62, 0.18, 0.82),
            'jaw_region': (0.62, 0.82, 0.18, 0.82),
            'lower_face': (0.76, 0.96, 0.28, 0.72)
        }

        stats = {}
        for name, (y1r, y2r, x1r, x2r) in region_defs.items():
            y1, y2 = int(h * y1r), int(h * y2r)
            x1, x2 = int(w * x1r), int(w * x2r)
            lab_region = face_lab[y1:y2, x1:x2]
            gray_region = face_gray[y1:y2, x1:x2]
            if lab_region.size == 0 or gray_region.size == 0:
                continue

            lap = cv2.Laplacian(gray_region, cv2.CV_64F)
            stats[name] = {
                'l_mean': float(np.mean(lab_region[:, :, 0])),
                'a_mean': float(np.mean(lab_region[:, :, 1])),
                'b_mean': float(np.mean(lab_region[:, :, 2])),
                'texture': float(np.var(lap)),
                'noise': float(np.std(lap))
            }

        if len(stats) < 3:
            return {
                'detected': False,
                'score': 0.0,
                'regions': stats,
                'issue': 'Not enough face regions for comparison'
            }

        def color_distance(a, b):
            return float(np.sqrt(
                (a['l_mean'] - b['l_mean']) ** 2 +
                (a['a_mean'] - b['a_mean']) ** 2 +
                (a['b_mean'] - b['b_mean']) ** 2
            ))

        upper = stats.get('upper_face')
        middle = stats.get('middle_face')
        jaw = stats.get('jaw_region')
        lower = stats.get('lower_face')

        distances = []
        texture_diffs = []
        noise_diffs = []

        for target in [jaw, lower]:
            if target and upper:
                distances.append(color_distance(target, upper))
                texture_diffs.append(abs(target['texture'] - upper['texture']) / (upper['texture'] + 1e-6))
                noise_diffs.append(abs(target['noise'] - upper['noise']) / (upper['noise'] + 1e-6))
            if target and middle:
                distances.append(color_distance(target, middle))
                texture_diffs.append(abs(target['texture'] - middle['texture']) / (middle['texture'] + 1e-6))
                noise_diffs.append(abs(target['noise'] - middle['noise']) / (middle['noise'] + 1e-6))

        color_score = min((max(distances) if distances else 0) / 22.0, 1.0)
        texture_score = min((max(texture_diffs) if texture_diffs else 0) / 2.5, 1.0)
        noise_score = min((max(noise_diffs) if noise_diffs else 0) / 1.8, 1.0)
        score = float((color_score * 0.45) + (texture_score * 0.35) + (noise_score * 0.20))

        return {
            'detected': bool(score >= 0.55),
            'score': score,
            'color_score': float(color_score),
            'texture_score': float(texture_score),
            'noise_score': float(noise_score),
            'regions': stats,
            'face_box': {
                'x': int(x),
                'y': int(y),
                'width': int(w),
                'height': int(h)
            }
        }

    except Exception as e:
        logger.error(f"Face region consistency analysis failed: {str(e)}")
        return {
            'detected': False,
            'score': 0.0,
            'regions': {},
            'error': str(e)
        }

# ============================================================================
# COMPRESSION CONSISTENCY ANALYSIS
# ============================================================================

def analyze_compression_consistency(image_path):
    """
    Analyze JPEG compression consistency
    
    Different regions may have different compression patterns
    indicating splicing or manipulation
    
    Parameters:
    - image_path: Path to image
    
    Returns:
    - compression_score: Inconsistency score (0-1)
    """
    try:
        # Load image
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError("Could not load image")
        
        # Split into 8x8 blocks (JPEG compression block size)
        block_size = 8
        h, w = img.shape[:2]
        
        dct_energies = []
        
        # Analyze DCT energy of each block
        for y in range(0, h - block_size, block_size):
            for x in range(0, w - block_size, block_size):
                block = img[y:y+block_size, x:x+block_size].astype(np.float32)
                
                # Apply DCT to each channel
                for channel in range(3):
                    dct = fftpack.dct(fftpack.dct(block[:,:,channel], axis=0), axis=1)
                    energy = np.sum(np.abs(dct))
                    dct_energies.append(energy)
        
        dct_energies = np.array(dct_energies)
        
        # Calculate variance in DCT energies
        dct_variance = np.std(dct_energies) / (np.mean(dct_energies) + 1e-6)
        
        # Normalize to 0-1
        compression_score = min(dct_variance / 2.0, 1.0)
        
        logger.info(f"Compression analysis complete. Consistency score: {compression_score:.3f}")
        
        return {
            'compression_score': float(compression_score),
            'compression_inconsistency': bool(compression_score > 0.4)
        }
    
    except Exception as e:
        logger.error(f"Compression analysis failed: {str(e)}")
        return {
            'compression_score': 0.0,
            'compression_inconsistency': False,
            'error': str(e)
        }

# ============================================================================
# FACE-TO-BODY CONSISTENCY AND AI EDITOR WATERMARK ANALYSIS
# ============================================================================

def _skin_mask_bgr(img):
    """Return a conservative skin mask using YCrCb and HSV ranges."""
    ycrcb = cv2.cvtColor(img, cv2.COLOR_BGR2YCrCb)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    y, cr, cb = cv2.split(ycrcb)
    h, s, v = cv2.split(hsv)
    ycrcb_mask = (cr >= 133) & (cr <= 178) & (cb >= 75) & (cb <= 135) & (y >= 35)
    hsv_mask = (h <= 30) & (s >= 20) & (s <= 190) & (v >= 35)
    mask = (ycrcb_mask | hsv_mask).astype(np.uint8) * 255
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    return mask

def analyze_face_body_consistency(image_path):
    """
    Compare the detected face with visible non-face skin regions.

    Face-swap and face/body morphing often keeps the pasted face visually sharp
    while neck, hand, or body skin has a different color/noise profile. This
    module is designed for exactly that social-media safety case.
    """
    try:
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError("Could not load image")

        img_h, img_w = img.shape[:2]
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        faces = _detect_faces_for_path(image_path, img)

        if len(faces) == 0:
            return {
                'detected': False,
                'score': 0.0,
                'issue': 'No face detected for face-body analysis'
            }

        x, y, w, h = max(faces, key=lambda rect: rect[2] * rect[3])
        skin_mask = _skin_mask_bgr(img)
        lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)

        face_roi = img[y:y + h, x:x + w]
        face_mask = skin_mask[y:y + h, x:x + w]
        inner_face = np.zeros_like(face_mask)
        ix1, ix2 = int(w * 0.18), int(w * 0.82)
        iy1, iy2 = int(h * 0.18), int(h * 0.90)
        inner_face[iy1:iy2, ix1:ix2] = 255
        face_pixels_mask = (face_mask > 0) & (inner_face > 0)

        if np.sum(face_pixels_mask) < max(80, (w * h) * 0.04):
            face_pixels_mask = inner_face > 0

        face_lab = cv2.cvtColor(face_roi, cv2.COLOR_BGR2LAB)
        face_gray = cv2.cvtColor(face_roi, cv2.COLOR_BGR2GRAY)
        face_pixels = face_lab[face_pixels_mask]
        face_noise = cv2.Laplacian(face_gray, cv2.CV_64F)
        face_noise_value = float(np.std(face_noise[face_pixels_mask])) if np.any(face_pixels_mask) else 0.0

        # Search under and beside the face. This usually includes neck, hands,
        # arms, or exposed body skin while excluding the face crop itself.
        sx1 = max(0, x - int(w * 1.6))
        sx2 = min(img_w, x + int(w * 2.6))
        sy1 = min(img_h, y + int(h * 0.62))
        sy2 = min(img_h, y + int(h * 3.4))
        search_mask = np.zeros((img_h, img_w), dtype=np.uint8)
        search_mask[sy1:sy2, sx1:sx2] = 255
        search_mask[max(0, y - 4):min(img_h, y + h + 4), max(0, x - 4):min(img_w, x + w + 4)] = 0
        body_mask = (skin_mask > 0) & (search_mask > 0)

        # Fallback: use any lower-half non-face skin if local body skin is tiny.
        if np.sum(body_mask) < 150:
            fallback = np.zeros((img_h, img_w), dtype=np.uint8)
            fallback[int(img_h * 0.35):img_h, :] = 255
            fallback[max(0, y - 8):min(img_h, y + h + 8), max(0, x - 8):min(img_w, x + w + 8)] = 0
            body_mask = (skin_mask > 0) & (fallback > 0)

        body_pixels = lab[body_mask]
        if len(body_pixels) < 150 or len(face_pixels) < 80:
            return {
                'detected': False,
                'score': 0.0,
                'face_skin_pixels': int(len(face_pixels)),
                'body_skin_pixels': int(len(body_pixels)),
                'issue': 'Not enough visible non-face skin for comparison'
            }

        face_mean = np.mean(face_pixels, axis=0)
        body_mean = np.mean(body_pixels, axis=0)
        color_distance = float(np.linalg.norm(face_mean - body_mean))

        body_gray = gray.copy()
        body_lap = cv2.Laplacian(body_gray, cv2.CV_64F)
        body_noise_value = float(np.std(body_lap[body_mask]))
        noise_ratio = abs(face_noise_value - body_noise_value) / (body_noise_value + 1e-6)

        face_l_std = float(np.std(face_pixels[:, 0]))
        body_l_std = float(np.std(body_pixels[:, 0]))
        lighting_gap = abs(face_l_std - body_l_std) / (body_l_std + 1e-6)

        color_score = min(color_distance / 30.0, 1.0)
        noise_score = min(noise_ratio / 1.6, 1.0)
        lighting_score = min(lighting_gap / 1.4, 1.0)
        score = float((color_score * 0.55) + (noise_score * 0.25) + (lighting_score * 0.20))

        return {
            'detected': bool(score >= 0.58 or color_score >= 0.78),
            'score': score,
            'color_score': float(color_score),
            'noise_score': float(noise_score),
            'lighting_score': float(lighting_score),
            'color_distance': color_distance,
            'face_skin_pixels': int(len(face_pixels)),
            'body_skin_pixels': int(len(body_pixels)),
            'face_box': {'x': int(x), 'y': int(y), 'width': int(w), 'height': int(h)}
        }

    except Exception as e:
        logger.error(f"Face-body consistency analysis failed: {str(e)}")
        return {
            'detected': False,
            'score': 0.0,
            'error': str(e)
        }

def detect_ai_editor_watermark(image_path):
    """
    Detect watermark-like AI editor marks near the bottom-right corner.

    This is not OCR. It looks for pale, low-saturation text/logo clusters in
    the common watermark area, useful for tools that export edited images with
    labels such as AI editor marks.
    """
    try:
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError("Could not load image")

        h, w = img.shape[:2]
        crop = img[int(h * 0.72):h, int(w * 0.48):w]
        if crop.size == 0:
            return {'detected': False, 'score': 0.0}

        hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
        gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
        low_sat_bright = ((hsv[:, :, 1] < 65) & (hsv[:, :, 2] > 110) & (hsv[:, :, 2] < 245)).astype(np.uint8)
        edges = cv2.Canny(gray, 60, 160)
        edge_ratio = float(np.mean(edges > 0))
        mark_ratio = float(np.mean(low_sat_bright > 0))

        num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(low_sat_bright, 8)
        components = 0
        for i in range(1, num_labels):
            area = stats[i, cv2.CC_STAT_AREA]
            cw = stats[i, cv2.CC_STAT_WIDTH]
            ch = stats[i, cv2.CC_STAT_HEIGHT]
            if 12 <= area <= crop.shape[0] * crop.shape[1] * 0.18 and cw >= 4 and ch >= 4:
                components += 1

        score = min((mark_ratio / 0.12) * 0.55 + (edge_ratio / 0.16) * 0.25 + min(components / 4.0, 1.0) * 0.20, 1.0)

        # AI editor watermarks are usually compact logos/text near one edge.
        # A very large pale/low-saturation area is more often a background,
        # clothing, or repeated stock-photo watermark pattern, so do not treat
        # it as editor provenance.
        compact_mark = 0.025 <= mark_ratio <= 0.22
        detected = (components >= 2 and compact_mark and score >= 0.45)

        return {
            'detected': bool(detected),
            'score': float(score),
            'mark_ratio': mark_ratio,
            'edge_ratio': edge_ratio,
            'components': int(components),
            'compact_mark': bool(compact_mark)
        }

    except Exception as e:
        logger.error(f"AI editor watermark analysis failed: {str(e)}")
        return {
            'detected': False,
            'score': 0.0,
            'error': str(e)
        }

# ============================================================================
# MAIN FORENSIC ANALYSIS FUNCTION
# ============================================================================

def analyze_image_forensics(image_path):
    """
    Perform comprehensive forensic analysis on image
    
    Parameters:
    - image_path: Path to image file
    
    Returns:
    - Dictionary with all forensic analysis results
    """
    try:
        logger.info(f"Starting comprehensive forensic analysis: {image_path}")
        
        # Perform all analyses
        ela_results = perform_ela(image_path)
        noise_results = analyze_noise_consistency(image_path)
        color_results = analyze_color_distribution(image_path)
        abnormal_pixel_results = analyze_abnormal_pixels(image_path)
        face_results = detect_face_landmarks(image_path)
        face_region_results = analyze_face_region_consistency(image_path)
        face_body_results = analyze_face_body_consistency(image_path)
        watermark_results = detect_ai_editor_watermark(image_path)
        compression_results = analyze_compression_consistency(image_path)
        
        # Combine results
        forensic_analysis = {
            'ela': {
                'detected': ela_results.get('ela_detected', False),
                'score': ela_results.get('ela_score', 0)
            },
            'noise': {
                'inconsistency': noise_results.get('noise_inconsistency', False),
                'score': noise_results.get('noise_score', 0)
            },
            'color': {
                'anomaly': color_results.get('color_anomaly', False),
                'score': color_results.get('color_score', 0)
            },
            'abnormal_pixels': {
                'detected': abnormal_pixel_results.get('detected', False),
                'score': abnormal_pixel_results.get('score', 0),
                'abnormal_ratio': abnormal_pixel_results.get('abnormal_ratio', 0),
                'dark_ratio': abnormal_pixel_results.get('dark_ratio', 0),
                'bright_ratio': abnormal_pixel_results.get('bright_ratio', 0),
                'max_color_z': abnormal_pixel_results.get('max_color_z', 0),
                'abnormal_blocks': abnormal_pixel_results.get('abnormal_blocks', [])
            },
            'compression': {
                'inconsistency': compression_results.get('compression_inconsistency', False),
                'score': compression_results.get('compression_score', 0)
            },
            'faces': {
                'count': face_results.get('face_count', 0),
                'detected': face_results.get('faces_detected', False),
                'landmarks': face_results.get('face_landmarks', [])
            },
            'face_regions': {
                'detected': face_region_results.get('detected', False),
                'score': face_region_results.get('score', 0),
                'color_score': face_region_results.get('color_score', 0),
                'texture_score': face_region_results.get('texture_score', 0),
                'noise_score': face_region_results.get('noise_score', 0),
                'regions': face_region_results.get('regions', {}),
                'face_box': face_region_results.get('face_box', {})
            },
            'face_body': {
                'detected': face_body_results.get('detected', False),
                'score': face_body_results.get('score', 0),
                'color_score': face_body_results.get('color_score', 0),
                'noise_score': face_body_results.get('noise_score', 0),
                'lighting_score': face_body_results.get('lighting_score', 0),
                'color_distance': face_body_results.get('color_distance', 0),
                'face_skin_pixels': face_body_results.get('face_skin_pixels', 0),
                'body_skin_pixels': face_body_results.get('body_skin_pixels', 0),
                'face_box': face_body_results.get('face_box', {}),
                'issue': face_body_results.get('issue', '')
            },
            'ai_editor_watermark': {
                'detected': watermark_results.get('detected', False),
                'score': watermark_results.get('score', 0),
                'mark_ratio': watermark_results.get('mark_ratio', 0),
                'edge_ratio': watermark_results.get('edge_ratio', 0),
                'components': watermark_results.get('components', 0)
            }
        }
        
        logger.info("Forensic analysis complete")
        logger.info(f"Results: ELA={forensic_analysis['ela']['detected']}, "
                   f"Noise={forensic_analysis['noise']['inconsistency']}, "
                   f"Color={forensic_analysis['color']['anomaly']}")
        
        return forensic_analysis
    
    except Exception as e:
        logger.error(f"Forensic analysis failed: {str(e)}")
        return {
            'error': str(e),
            'ela': {'detected': False, 'score': 0},
            'noise': {'inconsistency': False, 'score': 0},
            'color': {'anomaly': False, 'score': 0},
            'abnormal_pixels': {'detected': False, 'score': 0},
            'compression': {'inconsistency': False, 'score': 0},
            'faces': {'count': 0, 'detected': False, 'landmarks': []},
            'face_regions': {'detected': False, 'score': 0},
            'face_body': {'detected': False, 'score': 0},
            'ai_editor_watermark': {'detected': False, 'score': 0}
        }
