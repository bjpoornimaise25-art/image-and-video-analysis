import streamlit as st
from PIL import Image
import numpy as np
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import ImageReader
import tempfile
import os

st.set_page_config(page_title="Document Scanner", layout="centered")

st.title("📄 Document Scanner")
st.write("Upload an image, convert it to black & white, and download it as a PDF.")

uploaded_file = st.file_uploader(
    "Upload a document image",
    type=["jpg", "jpeg", "png"]
)

if uploaded_file is not None:

    # Open image
    image = Image.open(uploaded_file)

    st.subheader("Original Image")
    st.image(image, use_container_width=True)

    if st.button("Convert to PDF"):

        # Convert to grayscale (black & white)
        gray_image = image.convert("L")

        # Improve contrast for scanned look
        bw_image = gray_image.point(lambda x: 0 if x < 140 else 255, '1')

        st.subheader("Scanned Preview")
        st.image(bw_image, use_container_width=True)

        # Save temporary image
        temp_image = tempfile.NamedTemporaryFile(delete=False, suffix=".png")
        bw_image.save(temp_image.name)

        # Create PDF
        pdf_path = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf").name

        c = canvas.Canvas(pdf_path, pagesize=letter)

        width, height = letter

        img = Image.open(temp_image.name)
        img_width, img_height = img.size

        aspect = img_height / img_width

        pdf_width = width - 40
        pdf_height = pdf_width * aspect

        if pdf_height > height - 40:
            pdf_height = height - 40
            pdf_width = pdf_height / aspect

        x = (width - pdf_width) / 2
        y = (height - pdf_height) / 2

        c.drawImage(
            ImageReader(temp_image.name),
            x,
            y,
            width=pdf_width,
            height=pdf_height
        )

        c.save()

        # Download button
        with open(pdf_path, "rb") as pdf_file:
            st.download_button(
                label="📥 Download PDF",
                data=pdf_file,
                file_name="scanned_document.pdf",
                mime="application/pdf"
            )

        # Cleanup
        os.unlink(temp_image.name)
