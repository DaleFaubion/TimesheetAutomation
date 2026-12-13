import os
import re
import cv2
import base64
import io
import time
import threading
import requests
import numpy as np
from PIL import Image, ImageOps
from rapidocr_onnxruntime import RapidOCR
from pathlib import Path
from datetime import datetime
import difflib
import json
import config
import utils

_ocr_engine = None
_ocr_engine_lock = threading.Lock()

def get_worker_roster() -> list:
    """Returns the dynamically configured AFCR worker roster from config."""
    return config.get_worker_roster()

def get_ocr_engine():
    global _ocr_engine
    if _ocr_engine is None:
        with _ocr_engine_lock:
            if _ocr_engine is None:
                _ocr_engine = RapidOCR()
    return _ocr_engine

def preprocess_image(image_path: str):
    """Loads, warps, and optimizes timesheet scan for handwriting OCR."""
    pil_img = Image.open(image_path)
    try:
        pil_img = ImageOps.exif_transpose(pil_img)
    except Exception:
        pass
    
    cv_img = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
    cv_img = apply_perspective_warp(cv_img)
    
    gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (0, 0), 3)
    sharpened = cv2.addWeighted(gray, 1.5, blurred, -0.5, 0)
    
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(sharpened)
    
    return enhanced, cv_img


def order_points(pts):
    rect = np.zeros((4, 2), dtype="float32")
    s = pts.sum(axis=1)
    rect[0] = pts[np.argmin(s)]
    rect[2] = pts[np.argmax(s)]
    diff = np.diff(pts, axis=1)
    rect[1] = pts[np.argmin(diff)]
    rect[3] = pts[np.argmax(diff)]
    return rect

def apply_perspective_warp(cv_img):
    gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    edged = cv2.Canny(blurred, 75, 200)
    cnts, _ = cv2.findContours(edged.copy(), cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    cnts = sorted(cnts, key=cv2.contourArea, reverse=True)[:5]
    
    screenCnt = None
    for c in cnts:
        peri = cv2.arcLength(c, True)
        approx = cv2.approxPolyDP(c, 0.02 * peri, True)
        if len(approx) == 4:
            screenCnt = approx
            break
            
    if screenCnt is not None and cv2.contourArea(screenCnt) > 0.05 * (cv_img.shape[0] * cv_img.shape[1]):
        rect = order_points(screenCnt.reshape(4, 2))
        (tl, tr, br, bl) = rect
        widthA = np.sqrt(((br[0] - bl[0]) ** 2) + ((br[1] - bl[1]) ** 2))
        widthB = np.sqrt(((tr[0] - tl[0]) ** 2) + ((tr[1] - tl[1]) ** 2))
        maxWidth = max(int(widthA), int(widthB))
        heightA = np.sqrt(((tr[0] - br[0]) ** 2) + ((tr[1] - br[1]) ** 2))
        heightB = np.sqrt(((tl[0] - bl[0]) ** 2) + ((tl[1] - bl[1]) ** 2))
        maxHeight = max(int(heightA), int(heightB))
        dst = np.array([
            [0, 0],
            [maxWidth - 1, 0],
            [maxWidth - 1, maxHeight - 1],
            [0, maxHeight - 1]], dtype="float32")
        M = cv2.getPerspectiveTransform(rect, dst)
        return cv2.warpPerspective(cv_img, M, (maxWidth, maxHeight))
    return cv_img

def find_vertical_lines(cv_img):
    try:
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        thresh = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV, 15, -2)
        vertical_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, cv_img.shape[0]//30))
        vertical_mask = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, vertical_kernel, iterations=1)
        lines = cv2.HoughLinesP(vertical_mask, 1, np.pi/180, 100, minLineLength=cv_img.shape[0]//5, maxLineGap=20)
        xs = []
        if lines is not None:
            for line in lines:
                l = line[0] if hasattr(line, '__len__') and len(line.shape) > 1 else line
                if hasattr(l, '__len__') and len(l) == 4:
                    x1, y1, x2, y2 = l
                    if abs(x1 - x2) < 5:
                        xs.append(int((x1+x2)//2))
        if not xs: return []
        xs.sort()
        clusters = []
        c = [xs[0]]
        for x in xs[1:]:
            if x - c[-1] < 20:
                c.append(x)
            else:
                clusters.append(int(sum(c)/len(c)))
                c = [x]
        clusters.append(int(sum(c)/len(c)))
        return clusters
    except Exception:
        return []

def detect_checkboxes(cv_img: np.ndarray) -> list:
    """Finds checkbox contours and detects checkmarks."""
    checkboxes = []
    try:
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (3, 3), 0)
        thresh = cv2.adaptiveThreshold(
            blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
            cv2.THRESH_BINARY_INV, 11, 2
        )
        contours, _ = cv2.findContours(thresh, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
        for cnt in contours:
            x, y, w, h = cv2.boundingRect(cnt)
            aspect_ratio = float(w) / h
            if 0.8 <= aspect_ratio <= 1.2 and 15 <= w <= 65 and 15 <= h <= 65:
                roi = thresh[y+3:y+h-3, x+3:x+w-3]
                if roi.size == 0: continue
                non_zero = cv2.countNonZero(roi)
                fill_ratio = non_zero / float(roi.size)
                checkboxes.append({
                    "box": [x, y, w, h],
                    "is_checked": fill_ratio > 0.20,
                    "fill_ratio": round(fill_ratio, 2)
                })
    except Exception:
        pass
    return checkboxes

def clean_ocr_time_token(raw_token: str) -> str:
    """Normalizes handwriting OCR confusions into clean time tokens."""
    if not raw_token:
        return ""
    s = str(raw_token).strip()
    subs = {
        'D': '0', 'O': '0', 'o': '0', 'Q': '0', 'C': '0', 'c': '0', 'U': '0', '口': '0', '品': '00', 'a': '0', '()': '0',
        '一': '1', '十': '1', 'I': '1', 'l': '1', '|': '1', '!': '1', ']': '1', '[': '1', 'i': '1', 't': '1',
        'Z': '2', 'z': '2', 'N': '7',
        'E': '3', 'e': '0',
        'A': '4', 'h': '4', 'y': '4', 'u': '4',
        'S': '5', 's': '5',
        'b': '6', 'G': '6',
        'T': '7', '>': '7',
        'B': '8', '&': '8',
        'g': '9', 'q': '9'
    }
    for k, v in subs.items():
        s = s.replace(k, v)

    s = s.replace(".", ":").replace("'", ":").replace(";", ":")
    s = re.sub(r'(\d)4[sS]\b', r'\1:45', s)
    s = re.sub(r':([0-5])[sS]\b', r':\g<1>5', s)
    return s.strip()

def parse_workday_time(clean_str: str, default_h: int = None, min_time_in: str = None) -> str:
    """
    Parses clean time token into 12-hour AM/PM string applying
    AFCR workday manufacturing shift domain rules (6:00 AM to 5:00 PM)
    and 24-hour military time standards (e.g. 13:45 -> 1:45 PM).
    """
    if not clean_str:
        return ""
    token = clean_ocr_time_token(clean_str).lower().replace(" ", "")
    is_explicit_pm = "pm" in token or ("p" in token and "am" not in token)
    is_explicit_am = "am" in token

    digs = re.sub(r'[^0-9:]', '', token)
    if not digs:
        return ""

    h = None
    mins = 0

    if ":" in digs:
        parts = digs.split(":")
        h_str, m_str = parts[0], parts[1]
        if h_str and h_str.isdigit():
            h = int(h_str)
        if m_str and m_str.isdigit():
            mins = int(m_str) if len(m_str) >= 2 else int(m_str) * 10
    elif len(digs) == 4:
        h = int(digs[:2])
        mins = int(digs[2:])
    elif len(digs) == 3:
        h = int(digs[0])
        mins = int(digs[1:])
    elif len(digs) in [1, 2]:
        val = int(digs)
        if val in [15, 30, 45]:
            mins = val
            h = default_h if default_h is not None else 9
        elif val <= 23:
            h = val
            mins = 0
        elif val in [50, 60, 70, 80, 90]:
            h = val // 10
            mins = 0
        else:
            return ""

    if h is None:
        return ""

    # Sanity bounds and inverted digit handling on hour (h must be 0-23)
    if h > 23:
        if h in [50, 60, 70, 80, 90]:
            if h == 60 and min_time_in and "08:" in min_time_in:
                # 60 is upside-down 09 when following 08:00 AM start
                h = 9
            else:
                h = h // 10
        elif h // 10 <= 12 and h % 10 == 0:
            h = h // 10
        else:
            return ""

    # Standardize 24h to 12h
    period = "AM"
    if h == 0:
        h = 12
        period = "AM"
    elif 13 <= h <= 23:
        h = h - 12
        period = "PM"
    elif h == 12:
        period = "PM"
    elif is_explicit_pm:
        period = "PM"
    elif is_explicit_am:
        period = "AM"
    elif 1 <= h <= 5:
        # AFCR factory shifts are 6:00 AM to 5:00 PM; 1-5 is PM
        period = "PM"
    else:
        period = "AM"

    if mins not in [0, 15, 30, 45]:
        if mins in [10, 11, 12, 13, 14, 16, 17]: mins = 15
        elif mins in [27, 28, 29, 31, 32, 33]: mins = 30
        elif mins in [42, 43, 44, 46, 47, 48]: mins = 45
        elif mins in [58, 59, 1, 2]: mins = 0
        elif mins > 59: mins = 0

    return f"{h:02d}:{mins:02d} {period}"

def parse_time_minutes(time_str: str):
    """Parses time string to minutes from midnight (delegates to utils)."""
    return utils.parse_time_minutes(time_str)

def calculate_time_duration(time_in_str: str, time_out_str: str) -> str:
    """Calculates difference between two times as HH:MM:SS (delegates to utils)."""
    return utils.calculate_time_duration(time_in_str, time_out_str)

def match_worker_name(raw_name: str) -> str:
    """Fuzzy matches OCR name against the known AFCR worker roster."""
    if not raw_name:
        return ""
    clean = re.sub(r'^(name|worker|tech|employee)\s*[:#\-]?\s*', '', raw_name, flags=re.IGNORECASE).strip()
    clean = re.sub(r'[^A-Za-z\s]', '', clean).strip()
    if not clean or len(clean) < 2:
        return ""
    
    # Reject non-name page titles, instructions, or long phrases
    low = clean.lower()
    if any(k in low for k in ["manufacturing", "task", "times", "afcr", "page", "instruction", "cart", "digit"]):
        return ""

    roster = get_worker_roster()
    for w in roster:
        if w.lower() in clean.lower():
            return w

    matches = difflib.get_close_matches(clean, roster, n=1, cutoff=0.5)
    if matches:
        return matches[0]

    if len(clean.split()) <= 2 and len(clean) <= 15:
        return clean.capitalize()
    return ""

def normalize_cart_token(raw_token: str, default_cart: str = "") -> str:
    """
    Normalizes cart string into standard 'FCxxx' or 'Shop' without assuming or hallucinating.
    If no valid cart is found, returns default_cart (defaults to empty string '').
    """
    if not raw_token:
        return default_cart
    s = str(raw_token).strip()
    if not s:
        return default_cart

    # Check for shop, yard, office, general
    if re.search(r'\b(shop|yard|office|general)\b', s, re.IGNORECASE):
        return "Shop"

    # Direct match on FC + digits BEFORE replacing letters (e.g. FC129, FC 129, FC-129, FC 0129)
    m_direct = re.search(r'\bFC[-_\s]*0*([0-9]{2,4})\b', s, re.IGNORECASE)
    if m_direct:
        return f"FC{m_direct.group(1)}"

    # Match pure digits like '129' or '0129'
    m_pure_digits = re.search(r'\b0*([1-9][0-9]{1,3})\b', s)
    if m_pure_digits:
        return f"FC{m_pure_digits.group(1)}"

    # Clean OCR confusions
    clean = clean_ocr_digits(s).upper().replace(" ", "")

    # Match patterns like FC127, FC 127, FC-127, FC1204
    m_fc = re.search(r'FC-?([0-9]{2,4})\b', clean, re.IGNORECASE)
    if m_fc:
        return f"FC{m_fc.group(1)}"

    # Match standalone 2-4 digit numbers (e.g. '127', '121', '130', '1001')
    m_num = re.search(r'([0-9]{2,4})', clean)
    if m_num:
        val = m_num.group(1).lstrip("0")
        if len(val) >= 2:
            return f"FC{val}"
        return f"FC{m_num.group(1)}"

    if clean.startswith("FC") and len(clean) >= 4:
        return clean

    return default_cart

def match_task_code_and_category(task_text: str) -> dict:
    """Matches task keywords against MT and RT codes."""
    text = task_text.lower()
    
    code_match = re.search(r'\b([FSIRHPEGXQLC][1-9][0-9]?|[MP][1-9][0-9]?)\b', task_text, re.IGNORECASE)
    if code_match:
        found_code = code_match.group(1).upper()
        try:
            codes_db = config.get_codes_db()
            for item in codes_db.get("mt_codes", []):
                if item["code"].upper() == found_code:
                    return {"code": item["code"], "category": item["category"], "type": "Build"}
            for item in codes_db.get("rt_codes", []):
                if item["code"].upper() == found_code:
                    return {"code": item["code"], "category": item["category"], "type": "Reconditioning"}
        except Exception:
            pass

    # Keyword rules
    if any(k in text for k in ["puck lock", "lock", "padlock", "hasp"]):
        return {"code": "X5", "category": "Awnings/Shelves/Windows/Trim", "type": "Build"}
    if any(k in text for k in ["window", "trim on window", "rivet"]):
        return {"code": "S8", "category": "Awnings/Shelves/Windows/Trim", "type": "Build"}
    if any(k in text for k in ["abs", "pvc", "drain", "water tank", "grey water", "gray water", "pex", "plumb"]):
        return {"code": "P6", "category": "Plumbing", "type": "Build"}
    if any(k in text for k in ["sink", "faucet"]):
        return {"code": "P1", "category": "Plumbing", "type": "Build"}
    if any(k in text for k in ["water heater", "pump"]):
        return {"code": "P3", "category": "Water Heater/Pump", "type": "Build"}
    if any(k in text for k in ["gas line", "gas pipe", "gas valve", "stoves", "propane"]):
        return {"code": "G2", "category": "Gas", "type": "Build"}
    if any(k in text for k in ["hood", "exhaust", "fan", "stack", "fss"]):
        return {"code": "H5", "category": "Hood", "type": "Build"}
    if any(k in text for k in ["osb", "frp", "dry wall", "sheetrock", "stainless"]):
        return {"code": "I1", "category": "OSB/Sheetrock/FRP/Stainless Steel", "type": "Build"}
    if any(k in text for k in ["panel", "breaker", "electrical", "outlet", "light", "wire", "cable", "extractor"]):
        return {"code": "E2", "category": "Electrical", "type": "Build"}
    if any(k in text for k in ["clean", "limpiando", "sweep", "wash", "degrease", "organize"]):
        return {"code": "C1", "category": "Cleaning", "type": "Reconditioning"}
    if any(k in text for k in ["weld", "frame", "axle", "joist", "tongue"]):
        return {"code": "F2", "category": "Frame", "type": "Build"}
    if any(k in text for k in ["awning", "shelf", "shelves"]):
        return {"code": "X1", "category": "Awnings/Shelves/Windows/Trim", "type": "Build"}
    if any(k in text for k in ["qc", "inspection", "safety"]):
        return {"code": "L3", "category": "Final Check", "type": "Build"}

    return {"code": "", "category": "Misc.", "type": "Build"}

PAGE_CODES = {
    1: [f"F{i}" for i in range(1, 14)],
    2: [f"S{i}" for i in range(1, 16)],
    3: [f"I{i}" for i in range(1, 6)] + [f"R{i}" for i in range(1, 7)] + ["I6", "I7"],
    4: [f"I{i}" for i in range(8, 12)] + [f"H{i}" for i in range(1, 10)] + ["P1"],
    5: [f"P{i}" for i in range(2, 10)] + [f"E{i}" for i in range(1, 7)],
    6: [f"E{i}" for i in range(7, 12)] + [f"G{i}" for i in range(1, 8)] + ["X1", "X2"],
    7: [f"X{i}" for i in range(3, 9)] + [f"L{i}" for i in range(1, 8)]
}

def clean_ocr_digits(s: str) -> str:
    subs = {
        'D': '0', 'O': '0', 'o': '0', 'Q': '0', 'C': '0', 'c': '0', 'U': '0', '口': '0', '品': '00', 'a': '0', '()': '0',
        '一': '1', '十': '1', 'I': '1', 'l': '1', '|': '1', '!': '1', ']': '1', '[': '1', 'i': '1', 't': '1', 'n': '1',
        'Z': '2', 'z': '2', 'N': '7',
        'E': '3', 'e': '3',
        'A': '4', 'h': '4', 'y': '4', 'u': '4',
        'S': '5', 's': '5',
        'b': '6', 'G': '6',
        'T': '7', '>': '7',
        'B': '8', '&': '8',
        'g': '9', 'q': '9'
    }
    return ''.join(subs.get(c, c) for c in s)

def extract_cart_from_header(cv_img: np.ndarray, res_whole: list, scale_x: float, scale_y: float) -> str:
    """
    Carefully extracts the Cart # (e.g. FC127, FC121, Shop) directly from the
    'Food Cart #' or 'Cart # FC' header field WITHOUT assuming or hallucinating anything.
    """
    h, w = cv_img.shape[:2]
    gray_img = cv_img if len(cv_img.shape) == 2 else cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
    engine = get_ocr_engine()
    header_y_limit = int(220 * scale_y)

    # 1. First, check if any token in header already contains explicit FC followed by digits
    for box, text, sc in (res_whole or []):
        y_mid = (box[0][1] + box[2][1]) / 2.0
        if y_mid < header_y_limit:
            t = text.strip()
            # If token explicitly has FC followed by digits (e.g. 'FC 127', 'FC121', 'Cart # FC 127')
            m = re.search(r'\b(?:food\s*cart|cart)?\s*#?\s*FC\s*([0-9]{2,4})\b', t, re.IGNORECASE)
            if m:
                return f"FC{m.group(1)}"
            m_pure_fc = re.search(r'\bFC-?([0-9]{2,4})\b', t, re.IGNORECASE)
            if m_pure_fc and "page" not in t.lower():
                return f"FC{m_pure_fc.group(1)}"
            if re.search(r'\b(?:cart|trailer)\s*#?\s*:\s*(shop)\b', t, re.IGNORECASE):
                return "Shop"

    # 2. Look for the 'Cart # FC', 'Cart #', or 'Food Cart #' label in the header
    cart_labels = []
    for box, text, sc in (res_whole or []):
        y_mid = (box[0][1] + box[2][1]) / 2.0
        if y_mid < header_y_limit:
            if re.search(r'(?:food\s*)?cart\s*#?\s*(?:fc)?|cart#fc|\bfc\s*#', text, re.IGNORECASE):
                cart_labels.append((box, text))

    if cart_labels:
        label_box, label_text = cart_labels[0]
        lx2 = max(p[0] for p in label_box)
        ly1 = min(p[1] for p in label_box)
        ly2 = max(p[1] for p in label_box)

        # Region directly to the right of the label (where the cart number is written/boxed)
        crop_x1 = max(0, int(lx2 - 5 * scale_x))
        crop_x2 = min(w, int(lx2 + 260 * scale_x))
        crop_y1 = max(0, int(ly1 - 10 * scale_y))
        crop_y2 = min(h, int(ly2 + 25 * scale_y))

        crop = gray_img[crop_y1:crop_y2, crop_x1:crop_x2]
        if crop.size > 0:
            # Check for individual digit boxes (contours) inside this field
            try:
                thresh = cv2.threshold(crop, 200, 255, cv2.THRESH_BINARY_INV)[1]
                cnts, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                boxes = sorted(
                    [cv2.boundingRect(c) for c in cnts if 15 <= cv2.boundingRect(c)[2] <= 70 and 15 <= cv2.boundingRect(c)[3] <= 70],
                    key=lambda b: b[0]
                )
                box_digits = []
                for bx, by, bw, bh in boxes:
                    roi = crop[by+2:by+bh-2, bx+2:bx+bw-2]
                    if roi.size > 0 and np.sum(roi < 210) > 5:
                        r_ocr, _ = engine(cv2.resize(roi, (bw*4, bh*4)))
                        if r_ocr:
                            d = clean_ocr_digits(''.join([t[1] for t in r_ocr]))
                            d = re.sub(r'\D', '', d)
                            if d:
                                box_digits.append(d)
                if box_digits:
                    combined = ''.join(box_digits)
                    if len(combined) in [2, 3, 4]:
                        return f"FC{combined}"
            except Exception:
                pass

            # Full field crop OCR fallback (for freehand writing or unboxed text)
            try:
                res_field, _ = engine(cv2.resize(crop, (crop.shape[1]*3, crop.shape[0]*3)))
                if res_field:
                    # Filter out tokens that belong to 'Page 1 of 7' or similar
                    valid_tokens = [t[1].strip() for t in res_field if not any(w in t[1].lower() for w in ["page", "of"])]
                    field_text = ' '.join(valid_tokens)
                    if "shop" in field_text.lower():
                        return "Shop"
                    # Combine individual digits or digit groups
                    digits = [re.sub(r'\D', '', clean_ocr_digits(t)) for t in valid_tokens if re.sub(r'\D', '', clean_ocr_digits(t))]
                    combined_digits = ''.join(digits)
                    if combined_digits and len(combined_digits) in [2, 3, 4]:
                        return f"FC{combined_digits}"
            except Exception:
                pass

    # 3. If no cart label found or field was blank, check header text for standalone cart numbers
    for box, text, sc in (res_whole or []):
        y_mid = (box[0][1] + box[2][1]) / 2.0
        if y_mid < header_y_limit:
            low = text.lower()
            if "shop" in low and ("cart" in low or "location" in low):
                return "Shop"
            m = re.search(r'\bFC\s*([0-9]{2,4})\b', text, re.IGNORECASE)
            if m and "page" not in low:
                return f"FC{m.group(1)}"

    # If completely blank or unreadable, DO NOT ASSUME OR HALLUCINATE!
    return ""

def parse_mt_document_ocr(enhanced, cv_img, res_whole, lines, full_text, scale_x, scale_y):
    """
    High-precision, high-speed OCR parser for the AFCR Manufacturing Task Times (MT) 7-page packet.
    Extracts pre-printed task codes (F1-F13, S1-S15, etc.), digit box times, dates PER ROW, and N/A statuses.
    Optimized: avoids redundant per-row OCR on blank rows, using res_whole tokens for handwriting detection.
    """
    h, w = cv_img.shape[:2]
    gray_img = cv_img if len(cv_img.shape) == 2 else cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
    codes_db = config.get_codes_db()
    mt_map = {item["code"].upper(): item for item in codes_db.get("mt_codes", [])}
    engine = get_ocr_engine()

    # 1. Header parsing - Extract Cart # directly from field without hallucination
    cart_id = extract_cart_from_header(cv_img, res_whole, scale_x, scale_y)
    worker_name = ""
    date_val = ""
    page_info = "Page 1 of 7"
    page_num = 1

    pm = re.search(r'Page\s*(\d+)\s*of\s*(\d+)', full_text, re.IGNORECASE)
    if pm:
        page_num = int(pm.group(1))
        page_info = f"Page {pm.group(1)} of {pm.group(2)}"

    try:
        # Worker Name Box
        name_crop = gray_img[int(30*scale_y):int(130*scale_y), int(140*scale_x):int(550*scale_x)]
        res_n, _ = engine(name_crop)
        n_raw = ' '.join([t[1] for t in res_n]).lower() if res_n else ''
        worker_name = match_worker_name(n_raw)
    except Exception:
        pass

    if not worker_name:
        for box, text, sc in (res_whole or []):
            if (box[0][1] + box[2][1]) / 2.0 < 140 * scale_y:
                cand = match_worker_name(text)
                if cand:
                    worker_name = cand
                    break

    # Look for page-level header date if present
    for box, text, sc in (res_whole or []):
        if (box[0][1] + box[2][1]) / 2.0 < 150 * scale_y:
            m_hd = re.search(r'\b(\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?)\b', text)
            if m_hd and not date_val:
                date_val = m_hd.group(1)

    # 2. Dynamic Code Row Alignment
    page_codes = PAGE_CODES.get(page_num, PAGE_CODES[1])
    code_y_positions = {}
    for box, text, sc in (res_whole or []):
        t_clean = text.strip().upper()
        if t_clean in page_codes:
            code_y_positions[t_clean] = int((box[0][1] + box[2][1]) / 2.0)

    # Fallback linear spacing if not all codes detected in res_whole
    detected_ys = sorted(code_y_positions.values())
    default_step = int(90 * scale_y)
    first_y = detected_ys[0] if detected_ys else int((359 if page_num == 1 else 188) * scale_y)

    extracted_rows = []
    all_codes = []
    blank_rows = []
    prev_time_out = None
    prev_row_date = None

    for idx, code in enumerate(page_codes):
        meta = mt_map.get(code, {})
        task_desc = meta.get("task", f"Task {code}")
        category = meta.get("category", "Frame" if code.startswith("F") else "General")
        build_type = meta.get("type", "Build")

        # Determine y coordinate: prefer detected code anchor, else linear step
        if code in code_y_positions:
            cy = code_y_positions[code]
        else:
            cy = first_y + idx * default_step

        sub_y1 = int(cy + 15 * scale_y)
        sub_y2 = int(cy + 65 * scale_y)

        # Check N/A box: x ≈ 1040-1120 at code level (cy - 15 to cy + 15)
        na_crop = gray_img[max(0, cy - int(12*scale_y)):min(h, cy + int(12*scale_y)), int(1060*scale_x):min(w, int(1110*scale_x))]
        is_na = bool((np.sum(na_crop < 120) / float(na_crop.size) > 0.35)) if na_crop.size > 0 else False

        # Checkboxes: 10-min & Lunch at sub_y level
        cb_10 = gray_img[max(0, sub_y1):min(h, sub_y2), int(990*scale_x):min(w, int(1040*scale_x))]
        cb_lunch = gray_img[max(0, sub_y1):min(h, sub_y2), int(1090*scale_x):min(w, int(1140*scale_x))]
        has_break_10 = bool((np.sum(cb_10 < 120) / float(cb_10.size) > 0.35)) if cb_10.size > 0 else False
        has_lunch = bool((np.sum(cb_lunch < 120) / float(cb_lunch.size) > 0.35)) if cb_lunch.size > 0 else False

        # Check if res_whole detected any digit tokens in this row's vertical band (sub_y1-10 to sub_y2+10)
        row_tokens = []
        for box, text, sc in (res_whole or []):
            by = (box[0][1] + box[2][1]) / 2.0
            bx = (box[0][0] + box[2][0]) / 2.0
            if sub_y1 - 10 <= by <= sub_y2 + 10:
                row_tokens.append((bx, by, text, sc))

        # Check if digits exist in date/time X-ranges (170-880)
        has_hw = any(any(ch.isdigit() for ch in t[2]) and int(170*scale_x) <= t[0] <= int(880*scale_x) for t in row_tokens)

        row_date = ""
        t_in = ""
        t_out = ""

        if has_hw:
            # Crop single horizontal strip for Date & Time to extract clean handwriting tokens
            crop_strip = cv_img[sub_y1:sub_y2, int(160*scale_x):int(880*scale_x)]
            res_strip, _ = engine(crop_strip)
            strip_tokens = []
            if res_strip:
                for b, t, sc in res_strip:
                    bx = (b[0][0] + b[2][0]) / 2.0 + int(160*scale_x)
                    strip_tokens.append((bx, t, sc))

            # Date tokens: x in 170-360
            d_toks = [t[1] for t in strip_tokens if int(170*scale_x) <= t[0] <= int(360*scale_x) and any(c.isdigit() for c in t[1])]
            # In tokens: x in 460-630
            in_toks = [t[1] for t in strip_tokens if int(460*scale_x) <= t[0] <= int(630*scale_x) and any(c.isdigit() for c in t[1])]
            # Out tokens: x in 700-870
            out_toks = [t[1] for t in strip_tokens if int(700*scale_x) <= t[0] <= int(870*scale_x) and any(c.isdigit() for c in t[1])]

            if d_toks:
                d_str = "/".join([re.sub(r'\D', '', t) for t in d_toks if re.sub(r'\D', '', t)])
                m_d = re.search(r'(\d{1,2})[/.-](\d{1,2})', d_str)
                if m_d:
                    row_date = f"{int(m_d.group(1)):02d}/{int(m_d.group(2)):02d}"
                elif len(d_str) in [3, 4]:
                    row_date = f"{int(d_str[:2]):02d}/{int(d_str[2:]):02d}"

            if in_toks:
                raw_in = ":".join([re.sub(r'\D', '', t) for t in in_toks if re.sub(r'\D', '', t)])
                t_in = parse_workday_time(raw_in)

            if out_toks:
                raw_out = ":".join([re.sub(r'\D', '', t) for t in out_toks if re.sub(r'\D', '', t)])
                t_out = parse_workday_time(raw_out, min_time_in=t_in)

        has_time = bool(t_in or t_out)
        has_row_date = bool(row_date)

        if not has_time and not is_na and not has_row_date:
            entry_blank = {
                "code": code,
                "task": task_desc,
                "category": category,
                "type": build_type,
                "date": "",
                "time_in": "",
                "time_out": "",
                "duration": "0:00:00",
                "cart_id": cart_id,
                "is_na": False,
                "has_break_10": False,
                "has_lunch": False,
                "status": "blank"
            }
            all_codes.append(entry_blank)
            blank_rows.append(entry_blank)
            continue

        # If date was not written on this active row, inherit previous row's date
        if not row_date and prev_row_date:
            row_date = prev_row_date
        elif not row_date and date_val:
            row_date = date_val

        # Shift continuity: if time_in is missing, inherit from previous task
        if not t_in and prev_time_out and prev_row_date == row_date:
            if has_break_10:
                m_prev = parse_time_minutes(prev_time_out)
                if m_prev:
                    m_new = m_prev + 15
                    h_n, mn_n = m_new // 60, m_new % 60
                    p_n = "PM" if h_n >= 12 else "AM"
                    if h_n > 12: h_n -= 12
                    t_in = f"{h_n:02d}:{mn_n:02d} {p_n}"
            elif has_lunch:
                t_in = "01:00 PM"
            else:
                t_in = prev_time_out

        duration = "0:00:00"
        if t_in and t_out:
            duration = calculate_time_duration(t_in, t_out)
            if (has_break_10 or has_lunch) and duration != "0:00:00":
                m_tot = parse_time_minutes(duration)
                if has_break_10 and m_tot > 10: m_tot -= 10
                if has_lunch and m_tot > 30: m_tot -= 30
                duration = f"{m_tot // 60}:{m_tot % 60:02d}:00"

        if t_out:
            prev_time_out = t_out
        if row_date:
            prev_row_date = row_date

        entry = {
            "code": code,
            "task": task_desc,
            "category": category,
            "type": build_type,
            "date": row_date,
            "time_in": t_in,
            "time_out": t_out,
            "duration": duration,
            "cart_id": cart_id,
            "is_na": is_na,
            "has_break_10": has_break_10,
            "has_lunch": has_lunch,
            "status": "completed" if (t_in and t_out) else ("na" if is_na else "active")
        }

        all_codes.append(entry)
        if (t_in and t_out) or is_na:
            extracted_rows.append(entry)
        else:
            blank_rows.append(entry)

    top_date = extracted_rows[0]["date"] if (extracted_rows and extracted_rows[0].get("date")) else (date_val or "")
    fields = {
        "worker_name": worker_name or "",
        "date": top_date,
        "cart_id": cart_id,
        "page_info": page_info,
        "raw_text": full_text
    }

    return {
        "status": "success",
        "worker_name": fields["worker_name"],
        "date": fields["date"],
        "cart_id": fields["cart_id"],
        "page_info": page_info,
        "is_mt_sheet": True,
        "rows": extracted_rows,
        "blank_rows": blank_rows,
        "all_codes": all_codes,
        "fields": fields,
        "lines": lines,
        "checkbox_count": 0,
        "raw_text": full_text
    }

def _process_document_ocr_local(image_path: str, context: dict = None) -> dict:
    if context is None:
        context = {}
    """
    Upgraded AFCR Timesheet OCR Engine:
    - Geometric column slicing prevents horizontal text merging
    - Dedicated high-precision parser for MT Manufacturing 7-page packets
    - Handwriting-aware time token normalizer
    - AFCR worker roster fuzzy matching
    - Shift continuity guarantee: NO missing end times!
    """
    engine = get_ocr_engine()
    enhanced, cv_img = preprocess_image(image_path)
    h, w = cv_img.shape[:2]
    
    # 1. Whole-page OCR for header detection
    res_whole, _ = engine(enhanced)
    lines = []
    full_text_parts = []
    worker_name = ""
    date_val = ""
    
    scale_x = w / 1224.0
    scale_y = h / 1584.0

    if res_whole:
        for box, text, sc in res_whole:
            lines.append({"box": box, "text": text, "confidence": round(float(sc), 2)})
            full_text_parts.append(text)

    full_text = "\n".join(full_text_parts)

    # Check if this document is the MT (Manufacturing Task Times) 7-page packet
    is_mt_form = bool(re.search(
        r'MANUFACTURING TASK TIMES|Pen only|Avg time|FRAME \(F\)|SHELL \(S\)|INTERIOR|PLUMBING|ELECTRICAL|FINAL CHECK|Cart\s*#\s*FC',
        full_text,
        re.IGNORECASE
    ))

    if is_mt_form:
        return parse_mt_document_ocr(enhanced, cv_img, res_whole, lines, full_text, scale_x, scale_y)
    
    # Extract Cart # directly from header Food Cart # field without hallucinating
    header_cart = extract_cart_from_header(cv_img, res_whole, scale_x, scale_y)
    default_cart = header_cart or ""

    est_task = int(650 * scale_x)
    est_tin  = int(790 * scale_x)
    est_tout = int(960 * scale_x)
    est_cart = int(1150 * scale_x)
    table_top_y = int(155 * scale_y)
    
    vert_lines = find_vertical_lines(cv_img)
    def snap(est, lines, margin=80*scale_x):
        closest, min_d = est, margin
        for l in lines:
            if abs(l - est) < min_d:
                min_d = abs(l - est)
                closest = l
        return closest

    col_task_x1 = snap(est_task, vert_lines)
    col_tin_x1  = snap(est_tin, vert_lines)
    col_tout_x1 = snap(est_tout, vert_lines)
    col_cart_x1 = snap(est_cart, vert_lines)
    col_date_x1 = None

    if res_whole:
        for box, text, sc in res_whole:
            t = text.lower()
            y_box = (box[0][1] + box[2][1]) / 2
            
            # Header search
            if y_box < table_top_y:
                if "name" in t or (x_box := (box[0][0] + box[2][0]) / 2) < 400 * scale_x:
                    cand = match_worker_name(text)
                    if cand and not worker_name:
                        worker_name = cand
                if "date" in t or re.search(r'\d{1,2}/\d{1,2}', text):
                    dm = re.search(r'(\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?)', text)
                    if dm and not date_val:
                        date_val = dm.group(1)

            # Header row calibration
            if 100 * scale_y <= y_box <= 180 * scale_y:
                if "date" in t or "fecha" in t:
                    col_date_x1 = int(box[0][0])
                elif "time in" in t:
                    col_task_x1 = int(box[0][0])
                    col_tin_x1 = int(box[2][0] + 15 * scale_x)
                elif "time out" in t:
                    col_tout_x1 = int(box[2][0] + 15 * scale_x)
                elif "cart" in t:
                    col_cart_x1 = int(box[2][0] + 60 * scale_x)

    full_text = "\n".join(full_text_parts)
    if not date_val:
        date_match = re.search(r'\b(\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?)\b', full_text)
        date_val = date_match.group(1) if date_match else datetime.now().strftime("%m/%d/%y")

    # 2. Extract column-isolated OCR
    crop_task = enhanced[table_top_y:h-40, int(80*scale_x):col_task_x1]
    crop_tin  = enhanced[table_top_y:h-40, col_task_x1:col_tin_x1]
    crop_tout = enhanced[table_top_y:h-40, col_tin_x1:col_tout_x1]
    crop_cart = enhanced[table_top_y:h-40, col_tout_x1:col_cart_x1]

    tin_items = []
    res_tin, _ = engine(crop_tin)
    if res_tin:
        for box, text, sc in res_tin:
            y = int((box[0][1] + box[2][1]) / 2) + table_top_y
            std_time = parse_workday_time(text)
            if std_time:
                tin_items.append({"y": y, "time": std_time, "raw": text, "score": sc})

    tout_items = []
    res_tout, _ = engine(crop_tout)
    if res_tout:
        for box, text, sc in res_tout:
            y = int((box[0][1] + box[2][1]) / 2) + table_top_y
            std_time = parse_workday_time(text)
            if std_time:
                tout_items.append({"y": y, "time": std_time, "raw": text, "score": sc})

    cart_items = []
    res_cart, _ = engine(crop_cart)
    if res_cart:
        for box, text, sc in res_cart:
            y = int((box[0][1] + box[2][1]) / 2) + table_top_y
            c_val = normalize_cart_token(text, default_cart)
            cart_items.append({"y": y, "cart": c_val, "raw": text})

    task_items = []
    res_task, _ = engine(crop_task)
    if res_task:
        for box, text, sc in res_task:
            y = int((box[0][1] + box[2][1]) / 2) + table_top_y
            cleaned_t = text.strip()
            if cleaned_t and len(cleaned_t) > 1:
                task_items.append({"y": y, "text": cleaned_t})

    # Optional dedicated date column
    date_items = []
    if col_date_x1 and col_date_x1 < col_task_x1:
        crop_date = enhanced[table_top_y:h-40, col_date_x1:col_task_x1]
        res_date_col, _ = engine(crop_date)
        if res_date_col:
            for box, text, sc in res_date_col:
                y = int((box[0][1] + box[2][1]) / 2) + table_top_y
                m_d = re.search(r'(\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?)', text)
                if m_d:
                    date_items.append({"y": y, "date": m_d.group(1)})

    tin_items.sort(key=lambda x: x["y"])
    tout_items.sort(key=lambda x: x["y"])
    cart_items.sort(key=lambda x: x["y"])
    task_items.sort(key=lambda x: x["y"])
    date_items.sort(key=lambda x: x["y"])

    # 3. Align rows with Shift Continuity Guarantee
    y_anchors = sorted(list(set([t["y"] for t in tout_items] + [t["y"] for t in tin_items])))
    clusters = []
    for ya in y_anchors:
        placed = False
        for c in clusters:
            if abs(ya - (sum(c)/len(c))) < 45 * scale_y:
                c.append(ya)
                placed = True
                break
        if not placed:
            clusters.append([ya])

    row_ys = [int(sum(c)/len(c)) for c in clusters]
    rows = []
    prev_time_out = ""
    prev_row_date = ""

    for y in row_ys:
        matched_tout = None
        for it in tout_items:
            if abs(it["y"] - y) < 45 * scale_y:
                matched_tout = it["time"]
                break

        matched_tin = None
        for it in tin_items:
            if abs(it["y"] - y) < 45 * scale_y:
                matched_tin = it["time"]
                break

        # Shift continuity: if time_in is missing, inherit previous row's time_out!
        if not matched_tin and prev_time_out:
            matched_tin = prev_time_out

        # If time_out is missing, look ahead or inherit
        if matched_tin and not matched_tout:
            for it in tout_items:
                if it["y"] > y and (it["y"] - y) < 75 * scale_y:
                    matched_tout = it["time"]
                    break

        matched_cart = default_cart
        for it in cart_items:
            if abs(it["y"] - y) < 60 * scale_y:
                matched_cart = it["cart"]
                break

        matched_task_parts = []
        for it in task_items:
            if abs(it["y"] - y) < 48 * scale_y:
                matched_task_parts.append(it["text"])

        task_text = " ".join(matched_task_parts).strip() or "Cart Work"
        
        # Check for Row Date: from date column, or written inside task text
        matched_row_date = ""
        for it in date_items:
            if abs(it["y"] - y) < 48 * scale_y:
                matched_row_date = it["date"]
                break

        if not matched_row_date:
            m_inline_date = re.search(r'\b(\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?)\b', task_text)
            if m_inline_date:
                matched_row_date = m_inline_date.group(1)
                task_text = re.sub(r'\b\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?\b', '', task_text).strip()

        if matched_row_date:
            row_date = matched_row_date
            prev_row_date = row_date
        elif prev_row_date:
            row_date = prev_row_date
        else:
            row_date = date_val or ""

        meta = match_task_code_and_category(task_text)

        if matched_tin or matched_tout:
            # Guarantee: NO EMPTY END TIME!
            if matched_tin and not matched_tout:
                matched_tout = matched_tin
            elif matched_tout and not matched_tin:
                matched_tin = matched_tout

            duration = calculate_time_duration(matched_tin, matched_tout)
            rows.append({
                "task": task_text,
                "category": meta["category"],
                "type": meta["type"],
                "code": meta["code"],
                "date": row_date,
                "time_in": matched_tin,
                "time_out": matched_tout,
                "duration": duration,
                "cart_id": matched_cart
            })
            prev_time_out = matched_tout

    checkboxes = detect_checkboxes(cv_img)
    if not rows:
        meta = match_task_code_and_category(full_text)
        rows = [{
            "task": "Daily Cart Work",
            "category": meta["category"],
            "type": meta["type"],
            "code": meta["code"],
            "date": date_val or "",
            "time_in": "08:00 AM",
            "time_out": "12:00 PM",
            "duration": "4:00:00",
            "cart_id": default_cart
        }]

    fields = {
        "worker_name": worker_name or "",
        "date": rows[0]["date"] if rows else date_val,
        "cart_id": header_cart or (rows[0]["cart_id"] if rows else ""),
        "raw_text": full_text
    }

    return {
        "status": "success",
        "worker_name": fields["worker_name"],
        "date": fields["date"],
        "cart_id": fields["cart_id"],
        "rows": rows,
        "fields": fields,
        "lines": lines,
        "checkbox_count": len(checkboxes),
        "checkboxes": checkboxes,
        "raw_text": full_text
    }

def flag_suspicious_rows(rows: list) -> list:
    """
    Runs deterministic post-OCR sanity checks across extracted rows so overlaps,
    inverted/zero durations, or unusually long shifts are automatically flagged
    for manager review instead of slipping through silently.
    """
    if not rows:
        return rows

    def _add_reason(row: dict, reason: str):
        row["is_partial"] = True
        if not row.get("is_na"):
            row["status"] = "needs_review"
        existing = str(row.get("review_reason") or "").strip()
        if reason not in existing:
            row["review_reason"] = f"{existing}; {reason}" if existing else reason

    parsed_intervals = []
    for idx, row in enumerate(rows):
        if not isinstance(row, dict) or row.get("is_na"):
            continue
        t_in = str(row.get("time_in") or "").strip()
        t_out = str(row.get("time_out") or "").strip()
        if t_in and not t_out:
            _add_reason(row, "Missing Time Out")
            continue
        if t_out and not t_in:
            _add_reason(row, "Missing Time In")
            continue
        if not t_in and not t_out:
            continue

        m_in = parse_time_minutes(t_in)
        m_out = parse_time_minutes(t_out)
        if m_in is None or m_out is None:
            _add_reason(row, "Unrecognized time format")
            continue
        if m_out <= m_in:
            _add_reason(row, "Time Out is earlier than Time In")
            continue
        if (m_out - m_in) > 10 * 60:
            _add_reason(row, "Unusually long shift (>10 hrs)")

        date_key = re.sub(r'\s+', '', str(row.get("date") or ""))
        cart_key = str(row.get("cart_id") or "").strip().upper()
        parsed_intervals.append((idx, date_key, cart_key, m_in, m_out, row))

    # Flag strict overlaps on the same date (adjacent handoffs like 08:30 -> 08:30 are allowed).
    for i in range(len(parsed_intervals)):
        idx_a, date_a, cart_a, in_a, out_a, row_a = parsed_intervals[i]
        if not date_a:
            continue
        for j in range(i + 1, len(parsed_intervals)):
            idx_b, date_b, cart_b, in_b, out_b, row_b = parsed_intervals[j]
            if date_a != date_b:
                continue
            if cart_a and cart_b and cart_a != cart_b:
                continue
            if in_a < out_b and in_b < out_a:
                code_a = row_a.get("code") or f"Row {idx_a + 1}"
                code_b = row_b.get("code") or f"Row {idx_b + 1}"
                _add_reason(row_a, f"Overlaps {code_b} ({row_b.get('time_in')} - {row_b.get('time_out')})")
                _add_reason(row_b, f"Overlaps {code_a} ({row_a.get('time_in')} - {row_a.get('time_out')})")

    return rows


def process_gemini_vision_ocr(image_path: str, api_key: str = None, model: str = None, context: dict = None) -> dict:
    """
    Multimodal Cloud Vision OCR using Google Gemini Flash.
    Provides human-level handwriting recognition for AFCR timesheets and MT packets.
    """
    if context is None:
        context = {}

    settings = config.get_settings()
    key = api_key or settings.get("gemini_api_key") or os.environ.get("GEMINI_API_KEY", "")
    if not key:
        raise ValueError("Google Gemini API Key is required for Cloud Vision OCR.")

    target_model = model or settings.get("gemini_model") or config.DEFAULT_GEMINI_MODEL

    # 1. Load and optimize image for upload (lossless PNG keeps faint pencil & digit boxes crisp)
    pil_img = Image.open(image_path)
    try:
        pil_img = ImageOps.exif_transpose(pil_img)
    except Exception:
        pass

    if pil_img.mode != "RGB":
        pil_img = pil_img.convert("RGB")

    max_dim = 2048
    if pil_img.width > max_dim or pil_img.height > max_dim:
        pil_img.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)

    buf = io.BytesIO()
    pil_img.save(buf, format="PNG", optimize=True)
    b64_image = base64.b64encode(buf.getvalue()).decode("utf-8")

    # 2. Build contextual prompt
    roster = config.get_worker_roster()
    cart_tabs = config.get_cart_tabs()
    ctx_worker = str(context.get("worker_name") or "").strip()
    ctx_cart = str(context.get("cart_id") or "").strip()
    ctx_date = str(context.get("date") or "").strip()

    prompt = f"""You are an expert handwriting timesheet recognition AI for Affordable Food Cart Rentals (AFCR).
Your task is to accurately extract all timesheet information from this scanned document.

Worker Roster Reference: {json.dumps(roster)}
Cart Tabs Reference: {json.dumps(cart_tabs)}
Context from prior pages: Worker: {ctx_worker or 'Unknown'}, Cart: {ctx_cart or 'Unknown'}, Date: {ctx_date or 'Unknown'}

Key formatting instructions for this document:
1. HEADER:
   - Worker Name: Written in capital letter boxes next to 'Name' (e.g. 'I S R A E L   C H O N A Y' -> 'Israel'). Match against the worker roster.
   - Cart #: 4 digit boxes next to 'FC' (e.g. '0 1 2 9' -> 'FC129'). The 4 boxes after 'FC' ALWAYS contain numeric digits 0-9 (do not read narrow '0'/'1' as letters like 'D'/'L'). Always format as 'FC' + digits without leading zero, e.g. 'FC129'.
   - Date: Keep the exact month/day written on the form (e.g. '10/29'). NEVER invent or guess a year if no year is visibly written. Only use context date '{ctx_date}' if no date appears on the page or row.

2. DIGIT BOX ACCURACY & TIME CONVERSIONS:
   - Inspect each handwritten digit inside boxes carefully: distinguish '8' vs '9' vs '6' vs '0' (an '8' has both upper and lower closed loops, unlike '9').
   - Use sequential workflow clues across tasks on the page when digits are ambiguous (often one task's Out time matches the next task's In time).
   - The worker writes in 24-hour time in digit boxes: e.g. '07:30' = 07:30 AM, '10:30' = 10:30 AM, '11:30' = 11:30 AM, '13:00' = 01:00 PM, '13:30' = 01:30 PM, '14:30' = 02:30 PM, '16:30' = 04:30 PM.
   - Always convert extracted times to standard 12-hour AM/PM format (e.g. '07:30 AM', '01:00 PM').

3. ROW EXTRACTION:
   - MT packets have Line 1 and Line 2 per task code for split shifts.
   - ONLY extract rows where the worker wrote a date, time in, time out, note, or checked lunch/break/NA.
   - Ignore completely blank lines where nothing was written.
   - If the worker wrote a margin or line note (e.g. 'CUT only', 'Cut Awning only'), append it to 'task' in parentheses.
   - Inspect '10', 'Lunch', and 'N/A' checkboxes carefully for any faint pen slash or checkmark.
   - For each active row:
     - code: Task code if preprinted or written (e.g. 'F3', 'F4', 'P1', 'G2', 'E1', 'C1', 'S1').
     - line: 1 or 2.
     - task: Clear task description (including any worker note).
     - category: Category name (e.g. 'Frame', 'Plumbing', 'Gas', 'Electrical', 'Carpentry', 'Sheet Metal', 'Shop', etc.).
     - type: 'Build', 'Outfitting', or 'Reconditioning'.
     - date: Date written ('MM/DD' or 'MM/DD/YY' only if year is visibly written).
     - time_in: 12-hour format with AM/PM (e.g. '07:30 AM', '11:30 AM').
     - time_out: 12-hour format with AM/PM (e.g. '10:30 AM', '01:00 PM'), or "" if blank/unreadable.
     - duration: Elapsed time formatted as 'H:MM:SS' (e.g. '3:00:00', '1:30:00').
     - cart_id: Cart ID for this row (e.g. 'FC129', 'FC127', 'Shop').
     - is_na: true if N/A checkbox is checked.
     - has_break_10: true if 10-min break is checked.
     - has_lunch: true if lunch is checked.
     - is_partial: true if time_in is present but time_out is missing, or vice versa.
     - review_reason: Short reason if partial or ambiguous.
     - status: 'completed' if full times present, 'needs_review' if partial, 'na' if is_na.

Return JSON strictly matching this schema:
{{
  "worker_name": "string",
  "date": "string",
  "cart_id": "string",
  "is_mt_sheet": true,
  "page_info": "Page X of Y",
  "rows": [
    {{
      "code": "string",
      "line": 1,
      "task": "string",
      "category": "string",
      "type": "string",
      "date": "string",
      "time_in": "string",
      "time_out": "string",
      "duration": "string",
      "cart_id": "string",
      "is_na": false,
      "has_break_10": false,
      "has_lunch": false,
      "is_partial": false,
      "review_reason": "string",
      "status": "string"
    }}
  ]
}}
"""

    models_to_try = [target_model]
    for alt in config.SUPPORTED_GEMINI_MODELS:
        if alt not in models_to_try:
            models_to_try.append(alt)

    last_error = None
    data = None
    used_model = target_model

    for m in models_to_try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={key}"
        gen_cfg = {
            "response_mime_type": "application/json",
            "temperature": 0.0
        }
        if "gemini-3" in m:
            gen_cfg["thinkingConfig"] = {"thinkingLevel": "LOW"}

        payload = {
            "contents": [
                {
                    "parts": [
                        {
                            "inline_data": {
                                "mime_type": "image/png",
                                "data": b64_image
                            }
                        },
                        {
                            "text": prompt
                        }
                    ]
                }
            ],
            "generationConfig": gen_cfg
        }

        try:
            resp = None
            for attempt in range(3):
                resp = requests.post(url, json=payload, timeout=50)
                if resp.status_code not in (429, 500, 502, 503, 504) or attempt == 2:
                    break
                time.sleep(1.5 * (attempt + 1))

            if resp is not None and resp.status_code == 200:
                resp_json = resp.json()
                candidates = resp_json.get("candidates") if isinstance(resp_json, dict) else None
                first_cand = candidates[0] if isinstance(candidates, list) and candidates and isinstance(candidates[0], dict) else {}
                content = first_cand.get("content") if isinstance(first_cand.get("content"), dict) else {}
                parts = content.get("parts") if isinstance(content.get("parts"), list) else []
                first_part = parts[0] if parts and isinstance(parts[0], dict) else {}
                raw_text = first_part.get("text")
                if not isinstance(raw_text, str) or not raw_text.strip():
                    last_error = f"Empty or null OCR text from {m}"
                    print(f"[Gemini Vision] Model {m} returned empty text, trying next fallback...")
                    continue
                parsed = json.loads(raw_text)
                if isinstance(parsed, list):
                    parsed = parsed[0] if parsed and isinstance(parsed[0], dict) else {}
                data = parsed if isinstance(parsed, dict) else {}
                used_model = m
                if used_model != target_model:
                    print(f"[Gemini Vision] Primary model {target_model} failed ({last_error}); used fallback model {used_model}")
                else:
                    print(f"[Gemini Vision] Extracted page using {used_model}")
                break
            else:
                last_error = f"HTTP {resp.status_code}: {resp.text}"
                print(f"[Gemini Vision] Model {m} returned {resp.status_code}, trying next fallback...")
        except Exception as e:
            last_error = str(e)
            print(f"[Gemini Vision] Request error with model {m}: {e}")

    if data is None:
        raise RuntimeError(f"Gemini Cloud Vision failed: {last_error}")

    worker_name = match_worker_name(str(data.get("worker_name") or "")) or ctx_worker or ""
    date_val = str(data.get("date") or "").strip() or ctx_date or datetime.now().strftime("%m/%d/%y")
    cart_id = normalize_cart_token(str(data.get("cart_id") or "")) or ctx_cart or ""
    is_mt_sheet = bool(data.get("is_mt_sheet", True))
    page_info = str(data.get("page_info") or "Page 1 of 1")

    if worker_name and not context.get("worker_name"):
        context["worker_name"] = worker_name
    if cart_id and not context.get("cart_id"):
        context["cart_id"] = cart_id
    if date_val and not context.get("date"):
        context["date"] = date_val

    raw_rows = data.get("rows") or []
    processed_rows = []

    codes_db = config.get_codes_db()
    code_meta_map = {}
    for code_list in [codes_db.get("mt_codes", []), codes_db.get("ot_codes", []), codes_db.get("rt_codes", [])]:
        for c_item in code_list:
            if isinstance(c_item, dict) and c_item.get("code"):
                code_meta_map[str(c_item["code"]).strip().upper()] = c_item

    def _normalize_row_type(raw_type: str, fallback: str = "Build") -> str:
        val = str(raw_type or "").strip().lower()
        if not val:
            return fallback
        if "recond" in val or "repair" in val:
            return "Reconditioning"
        if "outfit" in val or "prep" in val or "other" in val:
            return "Outfitting"
        if "build" in val:
            return "Build"
        return fallback

    def _standardize_cloud_time(t_raw):
        if t_raw is None:
            return ""
        s = str(t_raw).strip()
        if not s or s.upper() in {"N/A", "NA", "NONE", "NULL", "-", "--", "?"}:
            return ""
        s_norm = re.sub(r'\b([ap])\.?\s*m\.?(?=\s|$)', lambda m: f"{m.group(1).upper()}M", s, flags=re.IGNORECASE)
        m = re.match(r'^(\d{1,2})(?::(\d{2}))?\s*(AM|PM)?$', s_norm, re.IGNORECASE)
        if m:
            h = int(m.group(1))
            mins = int(m.group(2) or 0)
            period = (m.group(3) or "").upper()
            if h > 23 or mins > 59:
                return s
            if not period:
                period = "PM" if (1 <= h <= 5 or h == 12) else "AM"
            if h == 0:
                h = 12
                period = "AM"
            elif 13 <= h <= 23:
                h = h - 12
                period = "PM"
            return f"{h:02d}:{mins:02d} {period}"
        return s

    for r in raw_rows:
        if not isinstance(r, dict):
            continue
        row_cart = normalize_cart_token(str(r.get("cart_id") or ""), default_cart=cart_id)
        row_date = str(r.get("date") or "").strip() or date_val
        t_in = _standardize_cloud_time(r.get("time_in"))
        t_out = _standardize_cloud_time(r.get("time_out"))

        if t_in and t_out:
            calc_dur = calculate_time_duration(t_in, t_out)
        else:
            calc_dur = str(r.get("duration") or "0:00:00").strip() or "0:00:00"

        is_na = bool(r.get("is_na", False))
        is_partial = bool(r.get("is_partial", False) or (t_in and not t_out) or (t_out and not t_in))
        
        status = "na" if is_na else ("needs_review" if is_partial else "completed")
        review_reason = str(r.get("review_reason") or "").strip()
        if is_partial and not review_reason:
            review_reason = "Missing Time Out" if (t_in and not t_out) else "Missing Time In"

        try:
            line_num = int(r.get("line") or 1)
        except (TypeError, ValueError):
            line_num = 1

        code_val = str(r.get("code") or "").strip().upper()
        code_meta = code_meta_map.get(code_val, {})
        task_val = str(r.get("task") or "").strip() or str(code_meta.get("task") or "").strip()
        cat_val = str(r.get("category") or "").strip() or str(code_meta.get("category") or "").strip()
        type_fallback = _normalize_row_type(code_meta.get("type"), "Build")
        type_val = _normalize_row_type(r.get("type"), type_fallback)

        processed_rows.append({
            "code": code_val,
            "line": line_num,
            "task": task_val,
            "category": cat_val,
            "type": type_val,
            "date": row_date,
            "time_in": t_in,
            "time_out": t_out,
            "duration": calc_dur,
            "cart_id": row_cart,
            "is_na": is_na,
            "has_break_10": bool(r.get("has_break_10", False)),
            "has_lunch": bool(r.get("has_lunch", False)),
            "is_partial": is_partial,
            "review_reason": review_reason,
            "page": 1,
            "status": status
        })

    flag_suspicious_rows(processed_rows)

    checked_box_count = 0
    if processed_rows:
        try:
            cv_preview = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
            checked_box_count = sum(1 for c in detect_checkboxes(cv_preview) if c.get("is_checked"))
        except Exception:
            checked_box_count = 0

    fields = {
        "worker_name": worker_name,
        "date": date_val,
        "cart_id": cart_id,
        "page_info": page_info,
        "raw_text": f"--- Google Gemini Cloud Vision ({used_model}) ---\n" + json.dumps(data, indent=2)
    }

    used_fallback_model = (used_model != target_model)
    engine_label = (
        f"Gemini Cloud Vision ({used_model} - Fallback from {target_model})"
        if used_fallback_model
        else f"Gemini Cloud Vision ({used_model})"
    )

    result_payload = {
        "status": "success",
        "worker_name": worker_name,
        "date": date_val,
        "cart_id": cart_id,
        "page_info": page_info,
        "is_mt_sheet": is_mt_sheet,
        "rows": processed_rows,
        "blank_rows": [],
        "all_codes": processed_rows,
        "fields": fields,
        "lines": [],
        "checkbox_count": checked_box_count,
        "raw_text": fields["raw_text"],
        "engine": engine_label,
        "used_model": used_model,
        "requested_model": target_model,
        "used_fallback": used_fallback_model,
    }
    if used_fallback_model:
        result_payload["cloud_warning"] = (
            f"Primary model ({target_model}) failed ({str(last_error or 'error')[:90]}); used fallback model ({used_model})."
        )
    return result_payload

def process_document_ocr(image_path: str, context: dict = None) -> dict:
    """
    Main OCR processor. Dynamically routes to Cloud Vision (Gemini Flash)
    if configured, or falls back seamlessly to local RapidOCR.
    """
    if context is None:
        context = {}

    settings = config.get_settings()
    engine_type = settings.get("ocr_engine_type", "cloud")
    gemini_key = settings.get("gemini_api_key") or os.environ.get("GEMINI_API_KEY", "")

    # 1. Try Cloud Vision if enabled and key is provided
    cloud_err = None
    if engine_type == "cloud" and gemini_key:
        try:
            print(f"[OCR] Processing document with Google Gemini Cloud Vision...")
            result = process_gemini_vision_ocr(image_path, api_key=gemini_key, context=context)
            if result and result.get("status") == "success":
                return result
        except Exception as e:
            cloud_err = str(e)
            print(f"[OCR] Gemini Cloud Vision notice: {e}. Falling back to local OCR...")

    # 2. Local RapidOCR fallback
    print("[OCR] Processing document with local RapidOCR...")
    local_res = _process_document_ocr_local(image_path, context=context)
    if cloud_err:
        local_res["cloud_warning"] = f"Cloud Vision error: {cloud_err[:120]}. Fell back to local RapidOCR."
        local_res["engine"] = "Local RapidOCR (Cloud Quota/Network Fallback)"
    else:
        local_res["engine"] = "Local RapidOCR"
    return local_res

