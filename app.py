import streamlit as st
import cv2
import numpy as np
from streamlit_cropper import st_cropper
from PIL import Image, ImageOps
import json
from pathlib import Path

# --------------------------------------------------
# Page settings
# --------------------------------------------------
st.set_page_config(
    page_title="Bandage Color Scanner",
    layout="centered"
)

st.title("Bandage Color Scanner")

st.write(
    "Upload a photo of your bandage, select the "
    "colored gauze area, and analyze its color."
)

# --------------------------------------------------
# Load saved reference colors
# --------------------------------------------------
reference_file = (
    Path(__file__).parent / "reference_colors.json"
)

try:
    with open(reference_file, "r") as file:
        saved_colors = json.load(file)

    reference_colors = {
        label: np.array(color, dtype=float)
        for label, color in saved_colors.items()
    }

except (FileNotFoundError, json.JSONDecodeError) as error:
    st.error(f"Could not load reference colors: {error}")
    st.stop()

# --------------------------------------------------
# Upload image
# --------------------------------------------------
uploaded_file = st.file_uploader(
    "Choose a bandage photo",
    type=["jpg", "jpeg", "png"]
)

if uploaded_file is not None:

    # Read image and correct phone orientation
    try:
        pil_image = Image.open(uploaded_file)
        pil_image = ImageOps.exif_transpose(pil_image)
        pil_image = pil_image.convert("RGB")
    except Exception as error:
        st.error(f"Could not read image: {error}")
        st.stop()

    # Keep the original image for analysis
    original_rgb = np.array(pil_image)

    # Convert to OpenCV BGR format
    original_bgr = cv2.cvtColor(
        original_rgb,
        cv2.COLOR_RGB2BGR
    )

    # --------------------------------------------------
    # Display uploaded image
    # --------------------------------------------------
    st.subheader("Uploaded Bandage Photo")

    st.image(
        pil_image,
        caption="Original uploaded photo",
        use_container_width=True
    )

    # --------------------------------------------------
    # Prepare image for selection
    # --------------------------------------------------
    original_width, original_height = pil_image.size

    # Resize for display without stretching
    display_image = pil_image.copy()
    display_image.thumbnail((600, 600))

    display_width, display_height = display_image.size

    st.subheader("Select the Colored Area")

    st.write(
        "Use your mouse or finger to adjust the "
        "selection rectangle around the colored gauze."
    )

    # --------------------------------------------------
    # Touch-friendly crop selection
    # --------------------------------------------------
    cropped_image = st_cropper(
        display_image,
        realtime_update=True,
        box_color="#00FF00",
        aspect_ratio=None,
        return_type="image",
        key="bandage_cropper"
    )

    # --------------------------------------------------
    # Show selected region
    # --------------------------------------------------
    if cropped_image is not None:

        st.subheader("Selected Area Preview")

        st.image(
            cropped_image,
            caption="Area selected for color analysis",
            width=250
        )

        # --------------------------------------------------
        # Analyze selected area
        # --------------------------------------------------
        if st.button(
            "Analyze Selected Area",
            type="primary",
            use_container_width=True
        ):

            # Convert selected crop to RGB
            selected_rgb = np.array(
                cropped_image.convert("RGB")
            )

            # Convert to BGR, matching original method
            selected_bgr = cv2.cvtColor(
                selected_rgb,
                cv2.COLOR_RGB2BGR
            )

            if selected_bgr.size == 0:
                st.warning(
                    "Please select a larger area."
                )
                st.stop()

            # --------------------------------------------------
            # Calculate average BGR color
            # --------------------------------------------------
            average_color = np.mean(
                selected_bgr,
                axis=(0, 1)
            )

            st.subheader("Color Measurement")

            st.write(
                "Average color (BGR):",
                average_color
            )

            # Display RGB values
            blue, green, red = average_color

            st.write(
                f"Red: {red:.1f}, "
                f"Green: {green:.1f}, "
                f"Blue: {blue:.1f}"
            )

            # Show measured color
            rgb_color = (
                int(np.clip(red, 0, 255)),
                int(np.clip(green, 0, 255)),
                int(np.clip(blue, 0, 255))
            )

            color_preview = Image.new(
                "RGB",
                (250, 70),
                rgb_color
            )

            st.image(
                color_preview,
                caption="Average selected color"
            )

            # --------------------------------------------------
            # Compare with reference colors
            # --------------------------------------------------
            st.subheader("Closest Reference Color")

            smallest_difference = float("inf")
            closest_reference = None

            for label, reference_color in reference_colors.items():

                difference = np.linalg.norm(
                    average_color - reference_color
                )

                st.write(
                    f"{label}: difference = "
                    f"{difference:.2f}"
                )

                if difference < smallest_difference:
                    smallest_difference = difference
                    closest_reference = label

            # --------------------------------------------------
            # Display final result
            # --------------------------------------------------
            if closest_reference is not None:

                st.success(
                    f"Closest match: {closest_reference}"
                )

                st.write(
                    f"Color difference: "
                    f"{smallest_difference:.2f}"
                )

                st.caption(
                    "This result estimates the closest "
                    "reference color. Wound pH alone "
                    "cannot diagnose infection."
                )

    else:
        st.info(
            "Please select an area of the bandage."
        )

else:
    st.info(
        "Upload a bandage photo to begin."
    )
