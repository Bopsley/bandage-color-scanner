import streamlit as st
import cv2
import numpy as np
from streamlit_cropper import st_cropper
from PIL import Image
import json
from pathlib import Path

# Location of our saved reference colors
reference_file = Path(
Path(__file__).parent / "reference_colors.json"
)

# Load the reference colors
with open(reference_file, "r") as file:
    saved_colors = json.load(file)

# Convert the colors into NumPy arrays
reference_colors = {
    label: np.array(color)
    for label, color in saved_colors.items()
}

st.title("Bandage Color Scanner")

st.write(
    "Upload a photo of your bandage to begin "
    "analyzing its color."
)

uploaded_file = st.file_uploader(
    "Choose a bandage photo",
    type=["jpg", "jpeg", "png"]
)

if uploaded_file is not None:

    # Display the uploaded photo
    st.image(
        uploaded_file,
        caption="Your uploaded photo",
        use_container_width=True
    )

    # Read the uploaded image
    file_bytes = np.asarray(
        bytearray(uploaded_file.getvalue()),
        dtype=np.uint8
    )

    image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

    # Convert the image from OpenCV format to a format for display
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    pil_image = Image.fromarray(image_rgb)

    # Let the user select the colored gauze area
    average_color = None

    cropped_image = st_cropper(
        pil_image,
        realtime_update=True,
        box_color="#00FF00",
        stroke_width=3,
        return_type="image",
        key="bandage_selector",
    )

    # Convert the cropped image to a NumPy array
    selected_area_rgb = np.array(cropped_image)

    # Convert RGB to BGR to match our reference colors
    selected_area = cv2.cvtColor(
        selected_area_rgb,
        cv2.COLOR_RGB2BGR
    )

    if selected_area.size > 0:
        average_color = np.mean(selected_area, axis=(0, 1))
        st.subheader("Selected Area Color")
        st.write("Average color (BGR):", average_color)


    # Show the result only if an image area is available
    if average_color is not None:

        st.subheader("Color Measurement")
        st.write("Average color (BGR):", average_color)

        # Compare the measured color with reference colors
        st.subheader("Closest Reference Color")

        smallest_difference = float("inf")
        closest_reference = None

        for label, reference_color in reference_colors.items():
            difference = np.linalg.norm(
                average_color - reference_color
            )

            if difference < smallest_difference:
                smallest_difference = difference
                closest_reference = label

            st.write(f"{label}: difference = {difference:.2f}")

        st.success(f"Closest match: {closest_reference}")
        st.write(f"Color difference: {smallest_difference:.2f}")

        # Show the color in RGB order too
        blue, green, red = average_color

        st.write(
            f"Red: {red:.1f}, "
            f"Green: {green:.1f}, "
            f"Blue: {blue:.1f}"
        )
