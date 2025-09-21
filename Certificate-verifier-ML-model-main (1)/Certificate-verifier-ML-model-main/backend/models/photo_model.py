import json
from typing import Dict, Any, List, Tuple

import cv2
import numpy as np

try:
    import face_recognition
except Exception:  # pragma: no cover
    face_recognition = None


def _read_image(image_path: str) -> np.ndarray:
    image = cv2.imdecode(np.fromfile(image_path, dtype=np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError(f"Unable to read image: {image_path}")
    return image


def _extract_faces(image: np.ndarray) -> List[np.ndarray]:
    if face_recognition is None:
        return []
    try:
        rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        boxes = face_recognition.face_locations(rgb, model="hog")
        faces = [rgb[top:bottom, left:right] for top, right, bottom, left in boxes]
        return faces
    except Exception:
        return []


def _encode_faces(faces: List[np.ndarray]) -> List[np.ndarray]:
    if face_recognition is None:
        return []
    encodings: List[np.ndarray] = []
    try:
        for face in faces:
            encs = face_recognition.face_encodings(face)
            if len(encs) > 0:
                encodings.append(encs[0])
    except Exception:
        pass
    return encodings


def verify_photo(original_path: str, uploaded_path: str) -> Dict[str, Any]:
    """
    Cross-check photos between original and uploaded certificate.
    - Detect if photo exists in original; enforce presence in uploaded.
    - If both present, compare embeddings using face_recognition.
    """
    result: Dict[str, Any] = {
        "model": "photo",
        "status": "tampered",
        "message": "",
        "photo_present_in_original": 0,
        "photo_present_in_uploaded": 0,
        "matched": 0,
        "num_photos_in_uploaded": 0,
    }

    try:
        original = _read_image(original_path)
        uploaded = _read_image(uploaded_path)

        orig_faces = _extract_faces(original)
        up_faces = _extract_faces(uploaded)
        result["photo_present_in_original"] = 1 if len(orig_faces) > 0 else 0
        result["photo_present_in_uploaded"] = 1 if len(up_faces) > 0 else 0
        result["num_photos_in_uploaded"] = int(len(up_faces))

        if len(orig_faces) == 0:
            # If original has no photo, uploaded must also not have one
            if len(up_faces) == 0:
                result["status"] = "authentic"
                result["message"] = "No photo expected, none found"
            else:
                result["status"] = "tampered"
                result["message"] = "Photo present in upload but not in original"
            return result

        # Original has a photo; uploaded must have photo(s)
        if len(up_faces) == 0:
            result["status"] = "tampered"
            result["message"] = "Missing photo in uploaded certificate"
            return result

        # Compare embeddings; uploaded can have multiple photos, any must match
        orig_encs = _encode_faces(orig_faces)
        upload_encs = _encode_faces(up_faces)

        if len(orig_encs) == 0 or len(upload_encs) == 0:
            result["status"] = "tampered"
            result["message"] = "Unable to encode faces for comparison"
            return result

        is_match = False
        try:
            tolerance = 0.6
            for oe in orig_encs:
                matches = face_recognition.compare_faces(upload_encs, oe, tolerance=tolerance)
                if any(matches):
                    is_match = True
                    break
        except Exception:
            is_match = False

        result["matched"] = 1 if is_match else 0
        if is_match:
            result["status"] = "authentic"
            result["message"] = "Photo matches the original"
        else:
            result["status"] = "tampered"
            result["message"] = "Photo does not match the original"

    except Exception as e:
        result["status"] = "tampered"
        result["message"] = f"Photo verification error: {str(e)}"

    return result


if __name__ == "__main__":
    import sys
    if len(sys.argv) != 3:
        print("Usage: python photo_model.py <original> <uploaded>")
        raise SystemExit(1)
    print(json.dumps(verify_photo(sys.argv[1], sys.argv[2]), indent=2))


