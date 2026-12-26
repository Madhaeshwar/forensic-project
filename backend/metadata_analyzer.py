"""
ForenShield - Metadata Analysis Module
Extracts and analyzes image metadata (EXIF, IPTC, XMP)

Includes:
- EXIF data extraction
- Editing software detection
- Timestamp analysis
- GPS information extraction
- Metadata consistency checks
"""

import exifread
from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS
import logging
import re
from datetime import datetime

logger = logging.getLogger(__name__)

# ============================================================================
# EMBEDDED TEXT / XMP EXTRACTION
# ============================================================================

def extract_embedded_text_metadata(image_path):
    """
    Extract software traces stored in PNG text chunks or XMP blocks.

    Many edited PNG files do not carry classic EXIF tags but still include
    editor provenance such as CreatorTool or softwareAgent inside XMP.
    """
    try:
        img = Image.open(image_path)
        info = getattr(img, 'info', {}) or {}
        text_parts = []

        for key, value in info.items():
            if isinstance(value, str):
                text_parts.append(f"{key}: {value}")
            elif isinstance(value, bytes):
                decoded = value.decode('utf-8', errors='ignore')
                if decoded:
                    text_parts.append(f"{key}: {decoded}")

        combined = "\n".join(text_parts)
        creator_tool = None
        software_agent = None

        creator_match = re.search(r'CreatorTool=\"([^\"]+)\"', combined, re.IGNORECASE)
        if creator_match:
            creator_tool = creator_match.group(1).strip()

        software_match = re.search(r'softwareAgent=\"([^\"]+)\"', combined, re.IGNORECASE)
        if software_match:
            software_agent = software_match.group(1).strip()

        return {
            'has_text_metadata': bool(text_parts),
            'creator_tool': creator_tool,
            'software_agent': software_agent,
            'raw_text': combined
        }
    except Exception as e:
        logger.warning(f"Embedded text metadata extraction failed: {str(e)}")
        return {
            'has_text_metadata': False,
            'creator_tool': None,
            'software_agent': None,
            'raw_text': ''
        }

# ============================================================================
# EXIF EXTRACTION
# ============================================================================

def extract_exif_data(image_path):
    """
    Extract EXIF data from image
    
    Parameters:
    - image_path: Path to image file
    
    Returns:
    - Dictionary with EXIF metadata
    """
    try:
        exif_data = {}
        
        with open(image_path, 'rb') as f:
            tags = exifread.process_file(f, details=False)
        
        for tag, value in tags.items():
            exif_data[tag] = str(value)
        
        logger.info(f"EXIF data extracted: {len(exif_data)} tags found")
        
        return exif_data
    
    except Exception as e:
        logger.warning(f"EXIF extraction failed: {str(e)}")
        return {}

# ============================================================================
# CAMERA AND DEVICE INFORMATION
# ============================================================================

def extract_camera_info(image_path):
    """
    Extract camera and device information
    
    Parameters:
    - image_path: Path to image file
    
    Returns:
    - Dictionary with camera specifications
    """
    try:
        img = Image.open(image_path)
        
        camera_info = {
            'format': img.format,
            'mode': img.mode,
            'width': img.width,
            'height': img.height,
            'size_kb': 0
        }
        
        # Get file size
        import os
        camera_info['size_kb'] = os.path.getsize(image_path) / 1024
        
        # Extract EXIF
        exif_data = img._getexif() if hasattr(img, '_getexif') else None
        
        if exif_data:
            for tag_id, value in exif_data.items():
                tag_name = TAGS.get(tag_id, tag_id)
                
                if tag_name == 'Make':
                    camera_info['manufacturer'] = str(value)
                elif tag_name == 'Model':
                    camera_info['camera_model'] = str(value)
                elif tag_name == 'DateTime':
                    camera_info['datetime'] = str(value)
                elif tag_name == 'LensModel':
                    camera_info['lens_model'] = str(value)
                elif tag_name == 'Software':
                    camera_info['software'] = str(value)
        
        logger.info(f"Camera info extracted: {camera_info}")
        
        return camera_info
    
    except Exception as e:
        logger.warning(f"Camera info extraction failed: {str(e)}")
        return {}

# ============================================================================
# GPS INFORMATION EXTRACTION
# ============================================================================

def extract_gps_info(image_path):
    """
    Extract GPS coordinates from image
    
    Parameters:
    - image_path: Path to image file
    
    Returns:
    - Dictionary with GPS coordinates and location
    """
    try:
        img = Image.open(image_path)
        
        gps_info = {
            'has_gps': False,
            'latitude': None,
            'longitude': None,
            'altitude': None
        }
        
        exif_data = img._getexif() if hasattr(img, '_getexif') else None
        
        if exif_data:
            for tag_id, value in exif_data.items():
                tag_name = TAGS.get(tag_id, tag_id)
                
                if tag_name == 'GPSInfo':
                    gps_data = {}
                    for gps_tag_id, gps_value in value.items():
                        gps_tag_name = GPSTAGS.get(gps_tag_id, gps_tag_id)
                        gps_data[gps_tag_name] = gps_value
                    
                    if 'GPSLatitude' in gps_data and 'GPSLongitude' in gps_data:
                        gps_info['has_gps'] = True
                        
                        # Convert to decimal degrees
                        lat_dms = gps_data['GPSLatitude']
                        lon_dms = gps_data['GPSLongitude']
                        
                        latitude = float(lat_dms[0]) + float(lat_dms[1]) / 60 + float(lat_dms[2]) / 3600
                        longitude = float(lon_dms[0]) + float(lon_dms[1]) / 60 + float(lon_dms[2]) / 3600
                        
                        if gps_data.get('GPSLatitudeRef') == 'S':
                            latitude = -latitude
                        if gps_data.get('GPSLongitudeRef') == 'W':
                            longitude = -longitude
                        
                        gps_info['latitude'] = float(latitude)
                        gps_info['longitude'] = float(longitude)
                        
                        if 'GPSAltitude' in gps_data:
                            gps_info['altitude'] = float(gps_data['GPSAltitude'])
        
        logger.info(f"GPS info extracted: Has GPS = {gps_info['has_gps']}")
        
        return gps_info
    
    except Exception as e:
        logger.warning(f"GPS extraction failed: {str(e)}")
        return {
            'has_gps': False,
            'latitude': None,
            'longitude': None,
            'altitude': None
        }

# ============================================================================
# EDITING SOFTWARE DETECTION
# ============================================================================

def detect_editing_software(image_path):
    """
    Detect editing software used on the image
    
    Looks for software fingerprints in metadata
    
    Parameters:
    - image_path: Path to image file
    
    Returns:
    - List of detected editing software
    """
    
    editing_software = []
    
    try:
        img = Image.open(image_path)
        exif_data = img._getexif() if hasattr(img, '_getexif') else None
        embedded_text = extract_embedded_text_metadata(image_path)
        
        # Software signatures to detect
        software_signatures = {
            'photoshop': ['Adobe Photoshop', 'Adobe', 'Photoshop', 'Adobe Express', 'Adobe Express Photos'],
            'gimp': ['GIMP', 'GNU Image Manipulation'],
            'lightroom': ['Lightroom', 'Adobe Lightroom'],
            'affinity': ['Affinity', 'Affinity Photo'],
            'capture_one': ['Capture One', 'Phase One'],
            'paint': ['Microsoft Paint', 'Paint'],
            'corel': ['CorelDRAW', 'Corel Photo'],
            'sketch': ['Sketch'],
        }
        
        if exif_data:
            for tag_id, value in exif_data.items():
                tag_name = TAGS.get(tag_id, tag_id)
                value_str = str(value).lower()
                
                if tag_name == 'Software':
                    for software, signatures in software_signatures.items():
                        for sig in signatures:
                            if sig.lower() in value_str:
                                editing_software.append(software)

        raw_text = embedded_text.get('raw_text', '').lower()
        if raw_text:
            for software, signatures in software_signatures.items():
                for sig in signatures:
                    if sig.lower() in raw_text:
                        editing_software.append(software)
        
        logger.info(f"Editing software detected: {editing_software}")
        
        return list(set(editing_software))  # Remove duplicates
    
    except Exception as e:
        logger.warning(f"Software detection failed: {str(e)}")
        return []

# ============================================================================
# METADATA CONSISTENCY ANALYSIS
# ============================================================================

def analyze_metadata_consistency(image_path):
    """
    Analyze consistency and completeness of metadata
    
    Parameters:
    - image_path: Path to image file
    
    Returns:
    - Dictionary with consistency checks
    """
    
    try:
        consistency = {
            'has_metadata': False,
            'complete': False,
            'issues': [],
            'metadata_score': 0
        }
        
        img = Image.open(image_path)
        exif_data = img._getexif() if hasattr(img, '_getexif') else None
        embedded_text = extract_embedded_text_metadata(image_path)

        if not exif_data and not embedded_text.get('has_text_metadata', False):
            consistency['issues'].append('No EXIF or text metadata found')
            logger.info("No EXIF metadata detected")
            return consistency

        consistency['has_metadata'] = True
        
        # Check for common EXIF fields
        required_tags = ['Make', 'Model', 'DateTime']
        found_tags = []
        
        if exif_data:
            for tag_id, value in exif_data.items():
                tag_name = TAGS.get(tag_id, tag_id)
                if tag_name in required_tags:
                    found_tags.append(tag_name)
        
        # Analyze EXIF completeness when EXIF exists.
        missing_tags = set(required_tags) - set(found_tags)
        if exif_data:
            if missing_tags:
                consistency['issues'].append(f"Missing EXIF tags: {', '.join(missing_tags)}")
            else:
                consistency['complete'] = True

        if embedded_text.get('creator_tool') or embedded_text.get('software_agent'):
            consistency['issues'].append('Text/XMP metadata contains editor provenance')
            consistency['complete'] = True
        
        # Check for edited metadata
        editing_software = detect_editing_software(image_path)
        if editing_software:
            consistency['issues'].append(f"Editing software detected: {', '.join(editing_software)}")
        
        # Calculate metadata score (0-1)
        score = len(found_tags) / len(required_tags) if required_tags else 0
        consistency['metadata_score'] = float(score)
        
        logger.info(f"Metadata consistency analyzed. Score: {consistency['metadata_score']}")
        
        return consistency
    
    except Exception as e:
        logger.warning(f"Consistency analysis failed: {str(e)}")
        return {
            'has_metadata': False,
            'complete': False,
            'issues': [str(e)],
            'metadata_score': 0
        }

# ============================================================================
# MAIN METADATA EXTRACTION FUNCTION
# ============================================================================

def extract_metadata(image_path):
    """
    Perform comprehensive metadata extraction
    
    Parameters:
    - image_path: Path to image file
    
    Returns:
    - Dictionary with all metadata information
    """
    
    try:
        logger.info(f"Starting metadata extraction: {image_path}")
        
        metadata = {
            'camera_info': extract_camera_info(image_path),
            'gps_info': extract_gps_info(image_path),
            'editing_software': detect_editing_software(image_path),
            'consistency': analyze_metadata_consistency(image_path),
            'exif_data': extract_exif_data(image_path),
            'text_metadata': extract_embedded_text_metadata(image_path)
        }
        
        logger.info("Metadata extraction complete")
        
        return metadata
    
    except Exception as e:
        logger.error(f"Metadata extraction failed: {str(e)}")
        return {
            'error': str(e),
            'camera_info': {},
            'gps_info': {'has_gps': False},
            'editing_software': [],
            'consistency': {'has_metadata': False, 'issues': []},
            'exif_data': {}
        }
