import streamlit as st
import cv2
import numpy as np
from PIL import Image
import io
import zipfile
import time
import random
import sys
import traceback

# Set UTF-8 encoding for stdout
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        pass

st.set_page_config(page_title="ToonForge Studio", page_icon="⚡", layout="wide")

# Initialize theme in session state
if 'theme' not in st.session_state:
    st.session_state.theme = 'dark'

# Initialize history
if 'history' not in st.session_state:
    st.session_state.history = []

# Get theme colors
def get_theme_colors():
    if st.session_state.theme == 'dark':
        return {
            'bg_gradient': 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
            'text_primary': '#ffffff',
            'text_secondary': '#e0e0e0',
            'card_bg': 'rgba(255, 255, 255, 0.05)',
            'button_gradient': 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
            'download_gradient': 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
        }
    else:  # light mode
        return {
            'bg_gradient': 'linear-gradient(135deg, #a8edea 0%, #fed6e3 100%)',
            'text_primary': '#2d3748',
            'text_secondary': '#4a5568',
            'card_bg': 'rgba(255, 255, 255, 0.7)',
            'button_gradient': 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
            'download_gradient': 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
        }

colors = get_theme_colors()

# Modern CSS with theme support
st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700&display=swap');
    
    * {{
        font-family: 'Poppins', sans-serif;
    }}
    
    .main {{
        background: {colors['bg_gradient']};
        background-attachment: fixed;
    }}
    
    .block-container {{
        padding-top: 2rem;
        padding-bottom: 2rem;
        background: {colors['card_bg']};
        backdrop-filter: blur(10px);
        border-radius: 20px;
        box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.37);
    }}
    
    .stButton>button {{
        width: 100%;
        background: {colors['button_gradient']};
        color: white;
        font-size: 16px;
        font-weight: 600;
        padding: 12px 24px;
        border-radius: 12px;
        border: none;
        box-shadow: 0 4px 15px 0 rgba(116, 75, 162, 0.4);
        transition: all 0.3s ease;
    }}
    
    .stButton>button:hover {{
        transform: translateY(-2px);
        box-shadow: 0 6px 20px 0 rgba(116, 75, 162, 0.6);
    }}
    
    .stDownloadButton>button {{
        background: {colors['download_gradient']};
        color: white;
        font-weight: 600;
        border-radius: 12px;
        border: none;
        padding: 10px 20px;
        box-shadow: 0 4px 15px 0 rgba(245, 87, 108, 0.4);
    }}
    
    .stDownloadButton>button:hover {{
        transform: translateY(-2px);
        box-shadow: 0 6px 20px 0 rgba(245, 87, 108, 0.6);
    }}
    
    h1 {{
        color: {colors['text_primary']};
        font-weight: 700;
        font-size: 3.5rem;
        text-align: center;
        margin-bottom: 0.5rem;
    }}
    
    h2, h3 {{
        color: {colors['text_primary']};
        font-weight: 600;
    }}
    
    .stMarkdown p {{
        color: {colors['text_secondary']};
    }}
    
    .stSelectbox, .stSlider, .stRadio, .stCheckbox {{
        color: {colors['text_primary']};
    }}
    
    .stSelectbox label, .stSlider label, .stRadio label, .stCheckbox label {{
        color: {colors['text_primary']} !important;
    }}
    
    .stTextInput label, .stNumberInput label {{
        color: {colors['text_primary']} !important;
    }}
    
    .sidebar .sidebar-content {{
        background: {colors['card_bg']};
        backdrop-filter: blur(10px);
        border-radius: 15px;
    }}
    
    .stAlert {{
        background: {colors['card_bg']};
        backdrop-filter: blur(10px);
        border-radius: 12px;
        border-left: 4px solid #667eea;
    }}
    
    /* Custom scrollbar */
    ::-webkit-scrollbar {{
        width: 10px;
        height: 10px;
    }}
    
    ::-webkit-scrollbar-track {{
        background: rgba(255, 255, 255, 0.1);
        border-radius: 10px;
    }}
    
    ::-webkit-scrollbar-thumb {{
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 10px;
    }}
    
    ::-webkit-scrollbar-thumb:hover {{
        background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
    }}
    </style>
""", unsafe_allow_html=True)

# Hero Section with Theme Toggle
col1, col2, col3 = st.columns([4, 1, 1])

with col1:
    st.markdown(f"""
        <div style='text-align: center; padding: 20px 0;'>
            <h1 style='font-size: 4rem; margin-bottom: 0; color: {colors['text_primary']};'>⚡ ToonForge Studio</h1>
            <p style='font-size: 1.3rem; color: {colors['text_secondary']}; font-weight: 300;'>
                Transform Reality into Art • Pure Digital Image Processing
            </p>
        </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("<br>", unsafe_allow_html=True)
    theme_icon = "🌙" if st.session_state.theme == 'dark' else "☀️"
    if st.button(f"{theme_icon} Toggle Theme", key="theme_toggle"):
        st.session_state.theme = 'light' if st.session_state.theme == 'dark' else 'dark'
        st.rerun()

# Sidebar controls
st.sidebar.markdown(f"""
    <div style='text-align: center; padding: 15px; background: rgba(102, 126, 234, 0.2); border-radius: 12px; margin-bottom: 20px;'>
        <h2 style='color: {colors['text_primary']}; margin: 0; font-size: 1.5rem;'>🎛️ Control Panel</h2>
    </div>
""", unsafe_allow_html=True)

# Processing mode
processing_mode = st.sidebar.radio(
    "🎯 Processing Mode",
    ["Single Image", "Webcam Capture", "Batch Processing", "Compare All Styles"],
    label_visibility="visible"
)

# Style Presets Library
st.sidebar.markdown("---")
st.sidebar.markdown(f"""
    <div style='background: rgba(102, 126, 234, 0.15); padding: 10px; border-radius: 8px; margin-bottom: 10px;'>
        <h3 style='color: {colors['text_primary']}; margin: 0; font-size: 1.1rem;'>🎨 Quick Presets</h3>
    </div>
""", unsafe_allow_html=True)

preset_options = {
    "⚙️ Custom": None,
    "💥 Vibrant Comic": {"smoothness": 5, "sigma_color": 100, "sigma_space": 100, "num_colors": 12, "edge_threshold": 120},
    "🌊 Soft Watercolor": {"smoothness": 12, "sigma_color": 120, "sigma_space": 120, "num_colors": 6, "edge_threshold": 180},
    "⚔️ Bold Anime": {"smoothness": 7, "sigma_color": 90, "sigma_space": 90, "num_colors": 8, "edge_threshold": 100},
    "🎬 Classic Toon": {"smoothness": 9, "sigma_color": 75, "sigma_space": 75, "num_colors": 8, "edge_threshold": 150},
    "✏️ Gentle Sketch": {"smoothness": 6, "sigma_color": 60, "sigma_space": 60, "num_colors": 10, "edge_threshold": 160},
    "🎭 Pop Art Punch": {"smoothness": 4, "sigma_color": 110, "sigma_space": 110, "num_colors": 6, "edge_threshold": 130},
}

selected_preset = st.sidebar.selectbox("Choose Preset", list(preset_options.keys()))

style = st.sidebar.selectbox(
    "🎨 Art Style",
    ["Classic Cartoon", "Comic Book", "Pencil Sketch", "Watercolor", "Oil Painting", "Pop Art", "Anime Style"]
)

st.sidebar.markdown("---")
st.sidebar.markdown(f"""
    <div style='background: rgba(102, 126, 234, 0.15); padding: 10px; border-radius: 8px; margin-bottom: 10px;'>
        <h3 style='color: {colors['text_primary']}; margin: 0; font-size: 1.1rem;'>⚙️ Fine Tune</h3>
    </div>
""", unsafe_allow_html=True)

# Load preset values if selected
if selected_preset != "⚙️ Custom" and preset_options[selected_preset] is not None:
    preset_values = preset_options[selected_preset]
    smoothness = st.sidebar.slider(
        "🔮 Smoothness", 3, 15, preset_values["smoothness"],
        help="Controls how smooth and flat the colors look. Higher = more cartoon-like with flatter regions. Lower = keeps more texture and details."
    )
    sigma_color = st.sidebar.slider(
        "🎨 Color Blend", 20, 150, preset_values["sigma_color"],
        help="How much similar colors blend together. Higher = more color mixing and smoother gradients. Lower = sharper color boundaries."
    )
    sigma_space = st.sidebar.slider(
        "📏 Spatial Range", 20, 150, preset_values["sigma_space"],
        help="How far the smoothing effect reaches. Higher = smoothing affects wider areas. Lower = only nearby pixels blend."
    )
    num_colors = st.sidebar.slider(
        "🌈 Color Count", 4, 16, preset_values["num_colors"],
        help="Number of colors in final image. Lower (4-6) = bold poster effect. Higher (12-16) = more realistic with subtle gradients."
    )
    edge_threshold = st.sidebar.slider(
        "✏️ Edge Strength", 50, 200, preset_values["edge_threshold"],
        help="Controls edge line thickness. Lower (50-100) = thick, bold outlines. Higher (150-200) = thin, delicate lines."
    )
else:
    smoothness = st.sidebar.slider(
        "🔮 Smoothness", 3, 15, 9,
        help="Controls how smooth and flat the colors look. Higher = more cartoon-like with flatter regions. Lower = keeps more texture and details."
    )
    sigma_color = st.sidebar.slider(
        "🎨 Color Blend", 20, 150, 75,
        help="How much similar colors blend together. Higher = more color mixing and smoother gradients. Lower = sharper color boundaries."
    )
    sigma_space = st.sidebar.slider(
        "📏 Spatial Range", 20, 150, 75,
        help="How far the smoothing effect reaches. Higher = smoothing affects wider areas. Lower = only nearby pixels blend."
    )
    num_colors = st.sidebar.slider(
        "🌈 Color Count", 4, 16, 8,
        help="Number of colors in final image. Lower (4-6) = bold poster effect. Higher (12-16) = more realistic with subtle gradients."
    )
    edge_threshold = st.sidebar.slider(
        "✏️ Edge Strength", 50, 200, 150,
        help="Controls edge line thickness. Lower (50-100) = thick, bold outlines. Higher (150-200) = thin, delicate lines."
    )

st.sidebar.markdown("---")
st.sidebar.markdown(f"""
    <div style='background: rgba(102, 126, 234, 0.15); padding: 10px; border-radius: 8px; margin-bottom: 10px;'>
        <h3 style='color: {colors['text_primary']}; margin: 0; font-size: 1.1rem;'>⚡ Performance</h3>
    </div>
""", unsafe_allow_html=True)

quality_mode = st.sidebar.radio(
    "Speed vs Quality",
    ["🚀 Fast (Recommended)", "⚖️ Balanced", "💎 High Quality"],
    help="Fast mode processes at lower resolution for speed. High Quality uses full resolution but is slower."
)

resize_enabled = st.sidebar.checkbox("Enable Resize")
if resize_enabled:
    resize_width = st.sidebar.number_input("Width (px)", min_value=100, max_value=2000, value=800)
    resize_height = st.sidebar.number_input("Height (px)", min_value=100, max_value=2000, value=600)
else:
    resize_width = None
    resize_height = None

# FILE VALIDATION AND HELPER FUNCTIONS

def validate_image_file(uploaded_file):
    """Validate uploaded image file"""
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
    
    if uploaded_file.size > MAX_FILE_SIZE:
        st.error(f"File too large: {uploaded_file.name} ({uploaded_file.size / 1024 / 1024:.1f}MB). Max: 10MB")
        return False
    
    try:
        file_bytes = np.asarray(bytearray(uploaded_file.read()), dtype=np.uint8)
        img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
        if img is None:
            st.error(f"Invalid image file: {uploaded_file.name}")
            return False
        uploaded_file.seek(0)  # Reset file pointer
        return True
    except Exception as e:
        st.error(f"Error reading {uploaded_file.name}: {str(e)}")
        return False

# IMAGE PROCESSING FUNCTIONS WITH ERROR HANDLING

def bilateral_smooth(img, d, sigma_color, sigma_space):
    try:
        return cv2.bilateralFilter(img, d, sigma_color, sigma_space)
    except Exception as e:
        st.warning(f"Smoothing error: {str(e)}")
        return img

def detect_edges(img, edge_threshold):
    try:
        gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
        blur = cv2.GaussianBlur(gray, (5, 5), 0)
        edges = cv2.Canny(blur, 50, 150)
        edges = 255 - edges
        _, mask = cv2.threshold(edges, edge_threshold, 255, cv2.THRESH_BINARY)
        return mask
    except Exception as e:
        st.warning(f"Edge detection error: {str(e)}")
        return np.ones((img.shape[0], img.shape[1]), dtype=np.uint8) * 255

def quantize_colors_kmeans(img, k, quality_mode):
    try:
        # Adjust processing scale based on quality mode
        if quality_mode == "🚀 Fast (Recommended)":
            scale = 0.25
            attempts = 2
        elif quality_mode == "⚖️ Balanced":
            scale = 0.4
            attempts = 3
        else:  # High Quality
            scale = 0.6
            attempts = 5
        
        h, w = img.shape[:2]
        small = cv2.resize(img, (int(w*scale), int(h*scale)))
        
        data = small.reshape((-1, 3)).astype(np.float32)
        criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 10, 1.0)
        _, labels, centers = cv2.kmeans(data, k, None, criteria, attempts, cv2.KMEANS_PP_CENTERS)
        centers = np.uint8(centers)
        quantized_small = centers[labels.flatten()].reshape(small.shape)
        
        return cv2.resize(quantized_small, (w, h))
    except Exception as e:
        st.warning(f"Color quantization error: {str(e)}")
        return img

def apply_classic_cartoon(img, smoothness, sigma_color, sigma_space, num_colors, edge_threshold, quality_mode):
    try:
        smooth = bilateral_smooth(img, smoothness, sigma_color, sigma_space)
        edges = detect_edges(img, edge_threshold)
        quantized = quantize_colors_kmeans(smooth, num_colors, quality_mode)
        edges_colored = cv2.cvtColor(edges, cv2.COLOR_GRAY2RGB)
        return cv2.bitwise_and(quantized, edges_colored)
    except Exception as e:
        st.error(f"Classic cartoon processing error: {str(e)}")
        return img

def apply_comic_book(img, smoothness, sigma_color, sigma_space, num_colors, quality_mode):
    try:
        smooth = bilateral_smooth(img, smoothness, sigma_color, sigma_space)
        quantized = quantize_colors_kmeans(smooth, num_colors, quality_mode)
        gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
        edges = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 9, 9)
        edges_colored = cv2.cvtColor(edges, cv2.COLOR_GRAY2RGB)
        return cv2.bitwise_and(quantized, edges_colored)
    except Exception as e:
        st.error(f"Comic book processing error: {str(e)}")
        return img

def apply_pencil_sketch(img):
    try:
        gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
        inv = 255 - gray
        blur = cv2.GaussianBlur(inv, (21, 21), 0)
        sketch = cv2.divide(gray, 255 - blur, scale=256)
        return cv2.cvtColor(sketch, cv2.COLOR_GRAY2RGB)
    except Exception as e:
        st.error(f"Pencil sketch processing error: {str(e)}")
        return img

def apply_watercolor(img, smoothness, edge_threshold):
    try:
        result = img.copy()
        result = cv2.bilateralFilter(result, 9, 90, 90)
        edges = detect_edges(img, edge_threshold)
        edges = cv2.cvtColor(edges, cv2.COLOR_GRAY2RGB)
        return cv2.addWeighted(result, 0.8, edges, 0.2, 0)
    except Exception as e:
        st.error(f"Watercolor processing error: {str(e)}")
        return img

def apply_oil_painting(img, quality_mode):
    try:
        result = img.copy()
        result = cv2.bilateralFilter(result, 9, 100, 100)
        quantized = quantize_colors_kmeans(result, 12, quality_mode)
        noise = np.random.randint(-10, 10, img.shape, dtype=np.int16)
        result = np.clip(quantized.astype(np.int16) + noise, 0, 255).astype(np.uint8)
        return result
    except Exception as e:
        st.error(f"Oil painting processing error: {str(e)}")
        return img

def apply_pop_art(img, num_colors, quality_mode):
    try:
        quantized = quantize_colors_kmeans(img, num_colors, quality_mode)
        lab = cv2.cvtColor(quantized, cv2.COLOR_RGB2LAB)
        l, a, b = cv2.split(lab)
        l = cv2.equalizeHist(l)
        enhanced = cv2.merge([l, a, b])
        result = cv2.cvtColor(enhanced, cv2.COLOR_LAB2RGB)
        return result
    except Exception as e:
        st.error(f"Pop art processing error: {str(e)}")
        return img

def apply_anime_style(img, smoothness, sigma_color, sigma_space, edge_threshold, quality_mode):
    try:
        smooth = bilateral_smooth(img, smoothness, sigma_color, sigma_space)
        quantized = quantize_colors_kmeans(smooth, 6, quality_mode)
        
        gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
        edges = cv2.Canny(gray, 100, 200)
        edges = cv2.dilate(edges, np.ones((2,2), np.uint8), iterations=1)
        edges = 255 - edges
        
        edges_colored = cv2.cvtColor(edges, cv2.COLOR_GRAY2RGB)
        return cv2.bitwise_and(quantized, edges_colored)
    except Exception as e:
        st.error(f"Anime style processing error: {str(e)}")
        return img

def resize_image(img, width, height):
    try:
        if width and height:
            return cv2.resize(img, (width, height))
        return img
    except Exception as e:
        st.warning(f"Resize error: {str(e)}")
        return img

def process_image(img, style, smoothness, sigma_color, sigma_space, num_colors, edge_threshold, resize_width, resize_height, quality_mode):
    try:
        # Auto-resize large images for performance
        h, w = img.shape[:2]
        max_dimension = 1200
        
        if max(h, w) > max_dimension:
            scale = max_dimension / max(h, w)
            img = cv2.resize(img, (int(w*scale), int(h*scale)))
        
        if resize_width and resize_height:
            img = resize_image(img, resize_width, resize_height)
        
        if style == "Classic Cartoon":
            return apply_classic_cartoon(img, smoothness, sigma_color, sigma_space, num_colors, edge_threshold, quality_mode)
        elif style == "Comic Book":
            return apply_comic_book(img, smoothness, sigma_color, sigma_space, num_colors, quality_mode)
        elif style == "Pencil Sketch":
            return apply_pencil_sketch(img)
        elif style == "Watercolor":
            return apply_watercolor(img, smoothness, edge_threshold)
        elif style == "Oil Painting":
            return apply_oil_painting(img, quality_mode)
        elif style == "Pop Art":
            return apply_pop_art(img, num_colors, quality_mode)
        elif style == "Anime Style":
            return apply_anime_style(img, smoothness, sigma_color, sigma_space, edge_threshold, quality_mode)
        
        return img
    except Exception as e:
        st.error(f"Processing error: {str(e)}")
        return img

def safe_process_image(img, *args, **kwargs):
    """Process image with comprehensive error handling"""
    try:
        result = process_image(img, *args, **kwargs)
        if result is None:
            st.error("Processing failed. Try reducing image size or changing quality mode.")
            return img
        return result
    except Exception as e:
        st.error(f"Processing failed: {str(e)}")
        st.error("Try reducing image size or changing quality mode.")
        return img

def clear_images():
    keys_to_delete = ['cartoon', 'original_image', 'batch_results', 'batch_originals', 'style_comparison', 'comparison_original']
    for key in keys_to_delete:
        if key in st.session_state:
            del st.session_state[key]
    st.rerun()

def add_to_history(original, cartoon, style, params):
    """Add processed image to history with memory optimization"""
    if len(st.session_state.history) >= 10:  # Keep max 10 items
        st.session_state.history.pop(0)
    
    # Resize images for history to save memory
    max_history_size = 400
    h, w = original.shape[:2]
    if max(h, w) > max_history_size:
        scale = max_history_size / max(h, w)
        original = cv2.resize(original, (int(w*scale), int(h*scale)))
        cartoon = cv2.resize(cartoon, (int(w*scale), int(h*scale)))
    
    st.session_state.history.append({
        'original': original,
        'cartoon': cartoon,
        'style': style,
        'params': params,
        'timestamp': time.strftime("%H:%M:%S")
    })

def create_before_after_animation(original, cartoon):
    try:
        frames = []
        original_pil = Image.fromarray(original)
        cartoon_pil = Image.fromarray(cartoon)
        
        for _ in range(10):
            frames.append(original_pil)
        for _ in range(10):
            frames.append(cartoon_pil)
        
        output = io.BytesIO()
        frames[0].save(output, format='GIF', save_all=True, append_images=frames[1:], 
                       duration=500, loop=0)
        output.seek(0)
        return output
    except Exception as e:
        st.error(f"Animation creation error: {str(e)}")
        return None

# Fun facts for loading screens
FUN_FACTS = [
    "🎨 The first cartoon was created in 1908 by Émile Cohl!",
    "💡 Bilateral filtering was invented by Tomasi and Manduchi in 1998.",
    "🌈 The human eye can distinguish about 10 million different colors!",
    "⚡ K-means clustering was first used in 1957 for signal processing.",
    "🎬 Disney animators used to draw 24 frames per second by hand!",
    "🖼️ Edge detection mimics how our brain processes visual information.",
    "🔬 The Canny edge detector was developed by John F. Canny in 1986.",
    "🎭 Pop Art emerged in the 1950s, focusing on bold colors and simple forms.",
    "📸 Digital image processing started in the 1960s at NASA!",
    "✨ A single image can contain millions of pixels of data!",
    "🎨 Bilateral filters preserve edges while smoothing - just like cartoon artists!",
    "🌟 Color quantization reduces millions of colors to just a handful!",
    "🖌️ Traditional cel animation used hand-painted transparent sheets.",
    "⚙️ Your image is being processed pixel by pixel right now!",
    "🎯 Gaussian blur is named after mathematician Carl Friedrich Gauss.",
]

def show_processing_animation(message="Processing"):
    """Show animated progress with fun facts"""
    fact = random.choice(FUN_FACTS)
    
    progress_placeholder = st.empty()
    fact_placeholder = st.empty()
    
    fact_placeholder.info(f"💡 **Did you know?** {fact}")
    
    progress_bar = progress_placeholder.progress(0)
    
    return progress_bar, fact_placeholder

# MAIN APPLICATION LOGIC - PART 3/3

# Wrap everything in try-except for global error handling
try:
    # Main app logic
    if processing_mode == "Single Image":
        st.markdown("""
            <div style='background: rgba(255,255,255,0.1); padding: 20px; border-radius: 15px; margin-bottom: 20px;'>
                <h2 style='color: white; margin: 0; text-align: center;'>📸 Single Image Mode</h2>
            </div>
        """, unsafe_allow_html=True)
        
        uploaded_file = st.file_uploader("📁 Upload Your Image", type=["jpg", "jpeg", "png", "bmp"])
        
        if uploaded_file is not None or 'original_image' in st.session_state:
            col_clear1, col_clear2, col_clear3 = st.columns([1, 1, 4])
            with col_clear1:
                if st.button("🗑️ Clear All", type="secondary"):
                    clear_images()
        
        if uploaded_file is not None:
            # Validate file
            if not validate_image_file(uploaded_file):
                st.stop()
            
            try:
                file_bytes = np.asarray(bytearray(uploaded_file.read()), dtype=np.uint8)
                original_image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
                
                if original_image is None:
                    st.error("❌ Failed to decode image. Please try a different file.")
                    st.stop()
                
                original_image = cv2.cvtColor(original_image, cv2.COLOR_BGR2RGB)
                st.session_state.original_image = original_image
                
                display_img = resize_image(original_image, resize_width, resize_height) if resize_enabled else original_image
                
                if st.button("⚡ Convert to Cartoon", type="primary"):
                    progress_bar, fact_placeholder = show_processing_animation()
                    
                    progress_bar.progress(20)
                    time.sleep(0.3)
                    
                    cartoon = safe_process_image(original_image, style, smoothness, sigma_color, 
                                          sigma_space, num_colors, edge_threshold, 
                                          resize_width if resize_enabled else None, 
                                          resize_height if resize_enabled else None,
                                          quality_mode)
                    
                    progress_bar.progress(100)
                    st.session_state.cartoon = cartoon
                    
                    # Add to history
                    params = {
                        'smoothness': smoothness,
                        'sigma_color': sigma_color,
                        'sigma_space': sigma_space,
                        'num_colors': num_colors,
                        'edge_threshold': edge_threshold
                    }
                    add_to_history(display_img, cartoon, style, params)
                    
                    fact_placeholder.empty()
                    progress_bar.empty()
                    st.success("✨ ToonForge complete!")
                
                display_mode = st.radio("🖼️ Display Mode", ["Side by Side", "Comparison Slider", "Animation"], horizontal=True)
                
                if 'cartoon' in st.session_state:
                    if display_mode == "Side by Side":
                        col1, col2 = st.columns(2)
                        with col1:
                            st.markdown("### 📷 Original")
                            st.image(display_img, use_container_width=True)
                        with col2:
                            st.markdown("### ⚡ ToonForged")
                            st.image(st.session_state.cartoon, use_container_width=True)
                    
                    elif display_mode == "Comparison Slider":
                        st.markdown("### 🔄 Slide to Compare")
                        slider_pos = st.slider("", 0, 100, 50, label_visibility="collapsed")
                        
                        h, w = st.session_state.cartoon.shape[:2]
                        split_point = int(w * slider_pos / 100)
                        
                        comparison = st.session_state.cartoon.copy()
                        comparison[:, :split_point] = display_img[:, :split_point]
                        
                        st.image(comparison, use_container_width=True)
                    
                    elif display_mode == "Animation":
                        st.markdown("### 🎬 Before/After Animation")
                        
                        progress_bar, fact_placeholder = show_processing_animation()
                        progress_bar.progress(50)
                        
                        gif_data = create_before_after_animation(display_img, st.session_state.cartoon)
                        
                        progress_bar.progress(100)
                        time.sleep(0.2)
                        fact_placeholder.empty()
                        progress_bar.empty()
                        
                        if gif_data:
                            st.image(gif_data, use_container_width=True)
                            
                            st.download_button(
                                label="📥 Download Animation (GIF)",
                                data=gif_data,
                                file_name="toonforge_animation.gif",
                                mime="image/gif"
                            )
                    
                    st.markdown("---")
                    col_dl1, col_dl2 = st.columns(2)
                    
                    with col_dl1:
                        cartoon_bgr = cv2.cvtColor(st.session_state.cartoon, cv2.COLOR_RGB2BGR)
                        _, buffer = cv2.imencode('.png', cartoon_bgr)
                        st.download_button(
                            label="💾 Download PNG",
                            data=buffer.tobytes(),
                            file_name=f"toonforge_{style.lower().replace(' ', '_')}.png",
                            mime="image/png"
                        )
                    
                    with col_dl2:
                        _, buffer_jpg = cv2.imencode('.jpg', cartoon_bgr)
                        st.download_button(
                            label="💾 Download JPG",
                            data=buffer_jpg.tobytes(),
                            file_name=f"toonforge_{style.lower().replace(' ', '_')}.jpg",
                            mime="image/jpeg"
                        )
                
                else:
                    st.markdown("### 📷 Original Image Preview")
                    st.image(display_img, use_container_width=True)
                    st.info("⚡ Click 'Convert to Cartoon' to start the magic!")
            
            except Exception as e:
                st.error(f"❌ Error processing image: {str(e)}")
                with st.expander("Show error details"):
                    st.code(traceback.format_exc())
        
        # Show History Gallery
        if len(st.session_state.history) > 0:
            st.markdown("---")
            st.markdown(f"""
                <div style='background: {colors['card_bg']}; padding: 15px; border-radius: 12px; margin: 20px 0;'>
                    <h3 style='color: {colors['text_primary']}; margin: 0;'>📚 History Gallery ({len(st.session_state.history)} items)</h3>
                </div>
            """, unsafe_allow_html=True)
            
            # Display history in reverse (newest first)
            for idx, item in enumerate(reversed(st.session_state.history)):
                with st.expander(f"🎨 {item['style']} - {item['timestamp']}", expanded=(idx==0)):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.image(item['cartoon'], caption="Result", use_container_width=True)
                    with col2:
                        st.write(f"**Style:** {item['style']}")
                        st.write(f"**Parameters:**")
                        st.write(f"- Smoothness: {item['params']['smoothness']}")
                        st.write(f"- Colors: {item['params']['num_colors']}")
                        st.write(f"- Edge: {item['params']['edge_threshold']}")
                        
                        # Download button for history item
                        cartoon_bgr = cv2.cvtColor(item['cartoon'], cv2.COLOR_RGB2BGR)
                        _, buffer = cv2.imencode('.png', cartoon_bgr)
                        st.download_button(
                            label="💾 Download This",
                            data=buffer.tobytes(),
                            file_name=f"toonforge_history_{idx}.png",
                            mime="image/png",
                            key=f"history_download_{idx}"
                        )
            
            # Clear history button
            if st.button("🗑️ Clear History"):
                st.session_state.history = []
                st.rerun()

    elif processing_mode == "Webcam Capture":
        st.markdown(f"""
            <div style='background: {colors['card_bg']}; padding: 20px; border-radius: 15px; margin-bottom: 20px;'>
                <h2 style='color: {colors['text_primary']}; margin: 0; text-align: center;'>📸 Webcam Capture Mode</h2>
                <p style='text-align: center; color: {colors['text_secondary']}; margin-top: 10px;'>Take a selfie and cartoonify it instantly!</p>
            </div>
        """, unsafe_allow_html=True)
        
        st.info("📷 Click the button below to capture from your webcam!")
        
        # Use Streamlit's camera_input
        camera_photo = st.camera_input("Take a photo")
        
        if camera_photo is not None:
            try:
                # Read the image
                file_bytes = camera_photo.getvalue()
                nparr = np.frombuffer(file_bytes, np.uint8)
                webcam_image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                
                if webcam_image is None:
                    st.error("❌ Failed to decode camera image. Please try again.")
                    st.stop()
                
                webcam_image = cv2.cvtColor(webcam_image, cv2.COLOR_BGR2RGB)
                st.session_state.original_image = webcam_image
                
                # Resize if needed
                display_img = resize_image(webcam_image, resize_width, resize_height) if resize_enabled else webcam_image
                
                # Show captured photo
                st.markdown("### 📷 Captured Photo")
                st.image(display_img, use_container_width=True)
                
                # Convert button
                if st.button("⚡ Cartoonify My Selfie!", type="primary"):
                    progress_bar, fact_placeholder = show_processing_animation()
                    
                    progress_bar.progress(20)
                    time.sleep(0.3)
                    
                    cartoon = safe_process_image(webcam_image, style, smoothness, sigma_color, 
                                          sigma_space, num_colors, edge_threshold, 
                                          resize_width if resize_enabled else None, 
                                          resize_height if resize_enabled else None,
                                          quality_mode)
                    
                    progress_bar.progress(100)
                    st.session_state.cartoon = cartoon
                    
                    # Add to history
                    params = {
                        'smoothness': smoothness,
                        'sigma_color': sigma_color,
                        'sigma_space': sigma_space,
                        'num_colors': num_colors,
                        'edge_threshold': edge_threshold
                    }
                    add_to_history(display_img, cartoon, style, params)
                    
                    fact_placeholder.empty()
                    progress_bar.empty()
                    st.success("✨ Selfie ToonForged!")
                
                # Display result if available
                if 'cartoon' in st.session_state:
                    st.markdown("---")
                    col1, col2 = st.columns(2)
                    with col1:
                        st.markdown("### 📷 Original Selfie")
                        st.image(display_img, use_container_width=True)
                    with col2:
                        st.markdown("### ⚡ ToonForged Selfie")
                        st.image(st.session_state.cartoon, use_container_width=True)
                    
                    # Download buttons
                    st.markdown("---")
                    col_dl1, col_dl2 = st.columns(2)
                    
                    with col_dl1:
                        cartoon_bgr = cv2.cvtColor(st.session_state.cartoon, cv2.COLOR_RGB2BGR)
                        _, buffer = cv2.imencode('.png', cartoon_bgr)
                        st.download_button(
                            label="💾 Download PNG",
                            data=buffer.tobytes(),
                            file_name=f"toonforge_selfie_{style.lower().replace(' ', '_')}.png",
                            mime="image/png"
                        )
                    
                    with col_dl2:
                        _, buffer_jpg = cv2.imencode('.jpg', cartoon_bgr)
                        st.download_button(
                            label="💾 Download JPG",
                            data=buffer_jpg.tobytes(),
                            file_name=f"toonforge_selfie_{style.lower().replace(' ', '_')}.jpg",
                            mime="image/jpeg"
                        )
            
            except Exception as e:
                st.error(f"❌ Camera error: {str(e)}")
                with st.expander("Show error details"):
                    st.code(traceback.format_exc())

    elif processing_mode == "Batch Processing":
        st.markdown("""
            <div style='background: rgba(255,255,255,0.1); padding: 20px; border-radius: 15px; margin-bottom: 20px;'>
                <h2 style='color: white; margin: 0; text-align: center;'>📦 Batch Processing Mode</h2>
            </div>
        """, unsafe_allow_html=True)
        
        uploaded_files = st.file_uploader("📁 Upload Multiple Images", type=["jpg", "jpeg", "png", "bmp"], 
                                         accept_multiple_files=True)
        
        if uploaded_files:
            # Limit batch size
            MAX_BATCH_SIZE = 20
            if len(uploaded_files) > MAX_BATCH_SIZE:
                st.warning(f"⚠️ Too many files! Processing first {MAX_BATCH_SIZE} images only.")
                uploaded_files = uploaded_files[:MAX_BATCH_SIZE]
            
            # Check total file size
            total_size = sum(f.size for f in uploaded_files)
            MAX_TOTAL_SIZE = 50 * 1024 * 1024  # 50MB
            if total_size > MAX_TOTAL_SIZE:
                st.error(f"❌ Total file size ({total_size / 1024 / 1024:.1f}MB) exceeds 50MB limit. Please reduce image sizes.")
                st.stop()
            
            st.info(f"📊 {len(uploaded_files)} images loaded")
            
            if st.button("⚡ Convert All Images", type="primary"):
                try:
                    fact = random.choice(FUN_FACTS)
                    st.info(f"💡 **Did you know?** {fact}")
                    
                    batch_results = []
                    batch_originals = []
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    
                    for idx, uploaded_file in enumerate(uploaded_files):
                        status_text.text(f"🎨 Processing image {idx + 1} of {len(uploaded_files)}...")
                        
                        try:
                            file_bytes = np.asarray(bytearray(uploaded_file.read()), dtype=np.uint8)
                            original = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
                            
                            if original is None:
                                st.warning(f"⚠️ Skipped {uploaded_file.name} - invalid image")
                                continue
                            
                            original = cv2.cvtColor(original, cv2.COLOR_BGR2RGB)
                            
                            cartoon = safe_process_image(original, style, smoothness, sigma_color, 
                                                  sigma_space, num_colors, edge_threshold,
                                                  resize_width if resize_enabled else None,
                                                  resize_height if resize_enabled else None,
                                                  quality_mode)
                            
                            batch_results.append(cartoon)
                            batch_originals.append(original)
                        
                        except Exception as e:
                            st.warning(f"⚠️ Error processing {uploaded_file.name}: {str(e)}")
                            continue
                        
                        progress_bar.progress((idx + 1) / len(uploaded_files))
                    
                    st.session_state.batch_results = batch_results
                    st.session_state.batch_originals = batch_originals
                    status_text.empty()
                    st.success(f"✅ Successfully processed {len(batch_results)} images!")
                
                except Exception as e:
                    st.error(f"❌ Batch processing error: {str(e)}")
                    with st.expander("Show error details"):
                        st.code(traceback.format_exc())
            
            if 'batch_results' in st.session_state and len(st.session_state.batch_results) > 0:
                st.markdown("---")
                st.markdown("### 🖼️ Results Gallery")
                
                cols_per_row = 3
                for i in range(0, len(st.session_state.batch_results), cols_per_row):
                    cols = st.columns(cols_per_row)
                    for j, col in enumerate(cols):
                        idx = i + j
                        if idx < len(st.session_state.batch_results):
                            with col:
                                st.image(st.session_state.batch_results[idx], 
                                       caption=f"Image {idx + 1}", use_container_width=True)
                
                st.markdown("---")
                if st.button("📥 Download All as ZIP"):
                    try:
                        with st.spinner("📦 Creating ZIP file..."):
                            zip_buffer = io.BytesIO()
                            with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
                                for idx, cartoon in enumerate(st.session_state.batch_results):
                                    cartoon_bgr = cv2.cvtColor(cartoon, cv2.COLOR_RGB2BGR)
                                    _, buffer = cv2.imencode('.png', cartoon_bgr)
                                    zip_file.writestr(f"toonforge_{idx + 1}.png", buffer.tobytes())
                            
                            zip_buffer.seek(0)
                            st.download_button(
                                label="💾 Download ZIP File",
                                data=zip_buffer,
                                file_name="toonforge_batch.zip",
                                mime="application/zip"
                            )
                    except Exception as e:
                        st.error(f"❌ Error creating ZIP: {str(e)}")

    elif processing_mode == "Compare All Styles":
        st.markdown("""
            <div style='background: rgba(255,255,255,0.1); padding: 20px; border-radius: 15px; margin-bottom: 20px;'>
                <h2 style='color: white; margin: 0; text-align: center;'>🎭 Style Comparison Mode</h2>
                <p style='text-align: center; color: #e0e0e0; margin-top: 10px;'>Generate all 7 styles at once!</p>
            </div>
        """, unsafe_allow_html=True)
        
        uploaded_file = st.file_uploader("📁 Upload Image", type=["jpg", "jpeg", "png", "bmp"], key="compare_upload")
        
        if uploaded_file is not None:
            if not validate_image_file(uploaded_file):
                st.stop()
            
            try:
                file_bytes = np.asarray(bytearray(uploaded_file.read()), dtype=np.uint8)
                original_image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
                
                if original_image is None:
                    st.error("❌ Failed to decode image. Please try a different file.")
                    st.stop()
                
                original_image = cv2.cvtColor(original_image, cv2.COLOR_BGR2RGB)
                
                display_img = resize_image(original_image, resize_width, resize_height) if resize_enabled else original_image
                
                if st.button("⚡ Generate All Styles", type="primary"):
                    try:
                        all_styles = ["Classic Cartoon", "Comic Book", "Pencil Sketch", "Watercolor", "Oil Painting", "Pop Art", "Anime Style"]
                        
                        fact = random.choice(FUN_FACTS)
                        st.info(f"💡 **Did you know?** {fact}")
                        
                        style_results = {}
                        progress_bar = st.progress(0)
                        status_text = st.empty()
                        
                        for idx, style_name in enumerate(all_styles):
                            status_text.text(f"🎨 Forging style {idx + 1}/7: {style_name}...")
                            
                            result = safe_process_image(display_img, style_name, smoothness, sigma_color, 
                                                 sigma_space, num_colors, edge_threshold,
                                                 None, None, quality_mode)
                            style_results[style_name] = result
                            progress_bar.progress((idx + 1) / len(all_styles))
                            time.sleep(0.1)
                        
                        st.session_state.style_comparison = style_results
                        st.session_state.comparison_original = display_img
                        status_text.empty()
                        st.success("✅ All styles generated!")
                    
                    except Exception as e:
                        st.error(f"❌ Style generation error: {str(e)}")
                        with st.expander("Show error details"):
                            st.code(traceback.format_exc())
                
                if 'style_comparison' in st.session_state:
                    st.markdown("---")
                    st.markdown("### 📷 Original Image")
                    st.image(st.session_state.comparison_original, use_container_width=True)
                    
                    st.markdown("### 🎨 All Styles")
                    
                    styles = list(st.session_state.style_comparison.keys())
                    cols_per_row = 3
                    
                    for i in range(0, len(styles), cols_per_row):
                        cols = st.columns(cols_per_row)
                        for j, col in enumerate(cols):
                            idx = i + j
                            if idx < len(styles):
                                style_name = styles[idx]
                                with col:
                                    st.markdown(f"**{style_name}**")
                                    st.image(st.session_state.style_comparison[style_name], use_container_width=True)
                                    
                                    cartoon_bgr = cv2.cvtColor(st.session_state.style_comparison[style_name], cv2.COLOR_RGB2BGR)
                                    _, buffer = cv2.imencode('.png', cartoon_bgr)
                                    st.download_button(
                                        label=f"💾 Download",
                                        data=buffer.tobytes(),
                                        file_name=f"toonforge_{style_name.lower().replace(' ', '_')}.png",
                                        mime="image/png",
                                        key=f"download_{style_name}"
                                    )
                    
                    st.markdown("---")
                    if st.button("📥 Download All Styles as ZIP"):
                        try:
                            with st.spinner("📦 Creating style pack..."):
                                zip_buffer = io.BytesIO()
                                with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
                                    orig_bgr = cv2.cvtColor(st.session_state.comparison_original, cv2.COLOR_RGB2BGR)
                                    _, orig_buffer = cv2.imencode('.png', orig_bgr)
                                    zip_file.writestr("00_original.png", orig_buffer.tobytes())
                                    
                                    for idx, (style_name, cartoon) in enumerate(st.session_state.style_comparison.items()):
                                        cartoon_bgr = cv2.cvtColor(cartoon, cv2.COLOR_RGB2BGR)
                                        _, buffer = cv2.imencode('.png', cartoon_bgr)
                                        zip_file.writestr(f"{idx+1:02d}_{style_name.lower().replace(' ', '_')}.png", buffer.tobytes())
                                
                                zip_buffer.seek(0)
                                st.download_button(
                                    label="💾 Download Complete Style Pack",
                                    data=zip_buffer,
                                    file_name="toonforge_all_styles.zip",
                                    mime="application/zip"
                                )
                        except Exception as e:
                            st.error(f"❌ Error creating ZIP: {str(e)}")
            
            except Exception as e:
                st.error(f"❌ Error processing image: {str(e)}")
                with st.expander("Show error details"):
                    st.code(traceback.format_exc())

    # Footer
    st.markdown("---")
    st.markdown("""
        <div style='text-align: center; padding: 20px; background: rgba(255,255,255,0.05); border-radius: 12px;'>
            <p style='color: #e0e0e0; margin: 0; font-size: 0.9rem;'>
                ⚡ <strong>ToonForge Studio</strong> | Powered by Pure Digital Image Processing
            </p>
            <p style='color: #b0b0b0; margin: 5px 0 0 0; font-size: 0.8rem;'>
                No AI • No Neural Networks • Just Pure Algorithm Magic ✨
            </p>
        </div>
    """, unsafe_allow_html=True)
except Exception as e:
    st.error("❌ An unexpected error occurred!")
    with st.expander("Show error details"):
        st.code(traceback.format_exc())
    st.info("💡 Try refreshing the page or uploading a different image.")
    st.markdown("---")
    if st.button("🔄 Refresh Page"):
        st.rerun()