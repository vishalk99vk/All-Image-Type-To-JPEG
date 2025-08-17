import zipfile
import os
from PIL import Image, UnidentifiedImageError
import shutil
import re
import streamlit as st

def sanitize_filename(filename):
    return re.sub(r'[\\/*?:"<>|=,&]', '_', filename)

def convert_zip_to_jpg_zip(zip_file):
    # Setup temp folders
    temp_dir = 'temp_images'
    jpg_dir = 'jpg_images'
    output_zip_path = 'converted_images.zip'

    # Clean previous runs
    for folder in [temp_dir, jpg_dir]:
        if os.path.exists(folder):
            shutil.rmtree(folder)
    os.makedirs(temp_dir, exist_ok=True)
    os.makedirs(jpg_dir, exist_ok=True)

    # Save uploaded ZIP
    with open("input.zip", "wb") as f:
        f.write(zip_file.getbuffer())

    # Extract input ZIP
    try:
        with zipfile.ZipFile("input.zip", 'r') as zip_ref:
            zip_ref.extractall(temp_dir)
            st.write("📂 Extracted files:", zip_ref.namelist())
    except zipfile.BadZipFile:
        st.error("❌ Invalid ZIP file selected.")
        return None

    # Convert all readable image files to .jpg
    converted_count = 0
    for root_dir, _, files in os.walk(temp_dir):
        for file in files:
            file_path = os.path.join(root_dir, file)
            try:
                img = Image.open(file_path).convert('RGB')
                safe_name = sanitize_filename(os.path.splitext(file)[0])
                new_filename = safe_name + '.jpg'
                img.save(os.path.join(jpg_dir, new_filename), 'JPEG')
                converted_count += 1
            except UnidentifiedImageError:
                st.warning(f"Skipped (not an image): {file}")
            except Exception as e:
                st.error(f"Error processing {file}: {e}")

    # Create output ZIP
    if converted_count == 0:
        st.warning("⚠️ No valid image files found to convert.")
        return None
    else:
        with zipfile.ZipFile(output_zip_path, 'w') as zipf:
            for file in os.listdir(jpg_dir):
                zipf.write(os.path.join(jpg_dir, file), arcname=file)
        return output_zip_path


# Streamlit UI
st.title("📦 ZIP → JPG Converter")
st.write("Upload a ZIP file containing images, and convert them all to JPG.")

uploaded_file = st.file_uploader("Choose a ZIP file", type="zip")

if uploaded_file is not None:
    if st.button("Convert to JPG ZIP"):
        output_zip = convert_zip_to_jpg_zip(uploaded_file)
        if output_zip:
            st.success("✅ Conversion complete!")
            with open(output_zip, "rb") as f:
                st.download_button(
                    label="⬇️ Download Converted ZIP",
                    data=f,
                    file_name="converted_images.zip",
                    mime="application/zip"
                )
