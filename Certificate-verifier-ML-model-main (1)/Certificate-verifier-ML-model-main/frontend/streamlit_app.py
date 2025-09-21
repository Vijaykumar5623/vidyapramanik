import io
import json
import traceback
from typing import Dict, Any

import streamlit as st
from PIL import Image
import os
import sys

# Ensure project root is on sys.path for 'backend' imports
_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_PROJECT_ROOT = os.path.abspath(os.path.join(_THIS_DIR, os.pardir))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from backend.main import verify_all


st.set_page_config(page_title="Certificate Verification", page_icon="✅", layout="centered")
st.title("Certificate Verification System")
st.write("Upload the original certificate and the certificate to verify.")


def _save_uploaded_file(uploaded_file) -> str:
    bytes_data = uploaded_file.read()
    # Use PIL to ensure it's a valid image and normalize
    image = Image.open(io.BytesIO(bytes_data)).convert("RGB")
    # Save to a temporary location in memory-backed object, but Streamlit needs a path
    # We'll write to a NamedTemporaryFile equivalent by saving to the working dir
    import uuid
    path = f".tmp_{uuid.uuid4().hex}.png"
    image.save(path)
    return path


with st.form("upload_form"):
    col1, col2 = st.columns(2)
    with col1:
        orig_file = st.file_uploader("Original Certificate", type=["png", "jpg", "jpeg", "webp", "bmp", "tiff"], key="orig")
    with col2:
        up_file = st.file_uploader("Uploaded Certificate", type=["png", "jpg", "jpeg", "webp", "bmp", "tiff"], key="up")
    submitted = st.form_submit_button("Verify")


if submitted:
    if not orig_file or not up_file:
        st.error("Please upload both original and uploaded certificates.")
    else:
        try:
            orig_path = _save_uploaded_file(orig_file)
            up_path = _save_uploaded_file(up_file)

            with st.spinner("Running verification models..."):
                results: Dict[str, Any] = verify_all(orig_path, up_path)

            st.subheader("Results")
            overall = results.get("overall_status", "tampered")
            if overall == "authentic":
                st.success("Overall Status: Authentic")
            else:
                st.error("Overall Status: Tampered")

            def show_block(title: str, data: Dict[str, Any]):
                st.markdown(f"### {title}")
                status = data.get("status")
                msg = data.get("message", "")
                if status == "authentic":
                    st.success(f"Status: {status}")
                else:
                    st.error(f"Status: {status}")
                st.write(msg)

                # Explicit presence flags
                for key in [
                    "photo_present_in_original",
                    "photo_present_in_uploaded",
                    "num_photos_in_uploaded",
                    "seal_present_in_original",
                    "seal_present_in_uploaded",
                    "signature_present_in_original",
                    "signature_present_in_uploaded",
                ]:
                    if key in data:
                        st.write(f"{key.replace('_', ' ').title()}: {bool(data[key]) if isinstance(data[key], int) else data[key]}")

                # Layout extras
                if title == "Layout" and "tampered_regions" in data:
                    boxes = data.get("tampered_regions", [])
                    st.write(f"SSIM Score: {data.get('ssim_score')}")
                    st.write(f"Aligned: {bool(data.get('aligned'))}")
                    if boxes:
                        st.warning(f"Tampered Regions: {len(boxes)}")
                    else:
                        st.info("No significant differing regions detected")

            show_block("Layout", results.get("layout", {}))
            show_block("Photo", results.get("photo", {}))
            show_block("Seal", results.get("seal", {}))
            show_block("Signature", results.get("signature", {}))

        except Exception:
            st.error("An error occurred during verification.")
            st.code(traceback.format_exc())


