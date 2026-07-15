import os
import re
import logging
import streamlit as st
import pandas as pd
from email_validator import validate_email, EmailNotValidError
from PIL import Image, ImageDraw, ImageFilter

# Setup standard logger
def get_logger(name):
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    return logger

logger = get_logger("SmartCampusUtils")

# --- Validation Utilities ---
def is_valid_email(email: str) -> bool:
    """Validate email address format."""
    try:
        validate_email(email, check_deliverability=False)
        return True
    except EmailNotValidError:
        return False

def validate_password_strength(password: str) -> tuple[bool, str]:
    """Validate password strength (length, uppercase, lowercase, numbers, specials)."""
    if len(password) < 8:
        return False, "Password must be at least 8 characters long."
    if not re.search(r"[A-Z]", password):
        return False, "Password must contain at least one uppercase letter."
    if not re.search(r"[a-z]", password):
        return False, "Password must contain at least one lowercase letter."
    if not re.search(r"\d", password):
        return False, "Password must contain at least one digit."
    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        return False, "Password must contain at least one special character (!@#$%^&* etc)."
    return True, "Strong password"

# --- Styling & CSS Injection ---
def inject_custom_css():
    """Inject assets/style.css into the Streamlit session."""
    css_path = os.path.join(os.path.dirname(__file__), "assets", "style.css")
    if os.path.exists(css_path):
        with open(css_path, "r") as f:
            css_content = f.read()
        st.markdown(f"<style>{css_content}</style>", unsafe_allow_html=True)
    else:
        logger.warning("assets/style.css not found, skipping CSS injection.")

# --- Data Exporter ---
def download_csv(df: pd.DataFrame, filename: str, label: str = "📥 Download CSV"):
    """Helper to convert pandas DataFrame to CSV download button."""
    csv_data = df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label=label,
        data=csv_data,
        file_name=filename,
        mime='text/csv',
        key=f"dl_btn_{filename}_{hash(filename)}"
    )

# --- Visual Asset Generator (PIL Fallbacks) ---
def ensure_visual_assets():
    """Verify assets folder and generate default beautiful placeholder images if missing."""
    assets_dir = os.path.join(os.path.dirname(__file__), "assets")
    os.makedirs(assets_dir, exist_ok=True)

    logo_path = os.path.join(assets_dir, "logo.png")
    bg_path = os.path.join(assets_dir, "background.jpg")

    # Generate Logo if missing
    if not os.path.exists(logo_path):
        try:
            logger.info("Generating assets/logo.png placeholder...")
            # Create a glowing glassmorphic futuristic emblem
            img = Image.new("RGBA", (200, 200), (15, 23, 42, 255)) # Dark slate
            draw = ImageDraw.Draw(img)
            
            # Draw gradient glowing circles
            for r in range(80, 20, -5):
                alpha = int(40 * (1 - r/80))
                draw.ellipse([100-r, 100-r, 100+r, 100+r], fill=(37, 99, 235, alpha)) # Deep Blue Glow
                draw.ellipse([110-r, 90-r, 110+r, 90+r], fill=(20, 184, 166, alpha))  # Teal Glow

            # Draw glowing cyber hexagon nodes
            import math
            points = []
            for i in range(6):
                angle = i * (math.pi / 3)
                x = 100 + int(45 * math.cos(angle))
                y = 100 + int(45 * math.sin(angle))
                points.append((x, y))
            
            draw.polygon(points, outline=(79, 70, 229, 255), width=3) # Indigo Hex
            
            # Internal core circle
            draw.ellipse([88, 88, 112, 112], fill=(20, 184, 166, 255), outline=(255, 255, 255, 255), width=2)
            
            # Save logo
            img.save(logo_path, "PNG")
            logger.info("assets/logo.png successfully created.")
        except Exception as e:
            logger.error(f"Failed to generate logo: {e}")

    # Generate Background if missing
    if not os.path.exists(bg_path):
        try:
            logger.info("Generating assets/background.jpg placeholder...")
            # Create 1920x1080 mesh gradient
            img = Image.new("RGB", (1200, 800), (15, 23, 42)) # base dark slate
            draw = ImageDraw.Draw(img)
            
            # Draw soft gradient radial fields to simulate premium mesh background
            # Top right indigo glow
            for r in range(500, 0, -25):
                alpha = int(120 * (1 - r/500))
                draw.ellipse([900-r, 100-r, 900+r, 100+r], fill=(79, 70, 229, alpha))
            
            # Bottom left teal/cyan glow
            for r in range(400, 0, -25):
                alpha = int(100 * (1 - r/400))
                draw.ellipse([200-r, 700-r, 200+r, 700+r], fill=(20, 184, 166, alpha))

            # Apply heavy blur to blend and create mesh gradient effect
            blurred_img = img.filter(ImageFilter.GaussianBlur(80))
            
            # Save background
            blurred_img.save(bg_path, "JPEG", quality=90)
            logger.info("assets/background.jpg successfully created.")
        except Exception as e:
            logger.error(f"Failed to generate background: {e}")

# Call automatically on load
ensure_visual_assets()
