import gradio as gr
import os
import json
import tempfile
from pathlib import Path

from google import genai
from google.genai import types
from PIL import Image

# Configuration
BEARD_STYLES_DIR = Path(__file__).parent / "beard_styles"
BEARD_STYLES_JSON = Path(__file__).parent / "beard_styles.json"
API_KEY = os.environ.get("GOOGLE_AI_API_KEY", "")

def load_beard_styles():
    """Load beard styles from folder, with optional display names from JSON."""
    # Load optional display names
    display_names = {}
    if BEARD_STYLES_JSON.exists():
        try:
            with open(BEARD_STYLES_JSON, "r") as f:
                display_names = json.load(f)
        except:
            pass
    
    # Scan folder for images
    styles = []
    valid_extensions = {".png", ".jpg", ".jpeg", ".webp"}
    
    if BEARD_STYLES_DIR.exists():
        for img_path in sorted(BEARD_STYLES_DIR.iterdir()):
            if img_path.suffix.lower() in valid_extensions:
                filename = img_path.name
                # Use display name from JSON if available, otherwise derive from filename
                if filename in display_names:
                    name = display_names[filename]
                else:
                    # Convert "beard_chin_strap.png" -> "Chin Strap"
                    name = img_path.stem.replace("beard_", "").replace("_", " ").title()
                styles.append({
                    "path": str(img_path),
                    "name": name,
                    "filename": filename
                })
    
    return styles

def generate_preview(user_image, selected_style_index, progress=gr.Progress()):
    """Call Google AI (Nano Banana Pro) to generate beard preview."""
    if user_image is None:
        raise gr.Error("Please upload your photo first")
    
    if selected_style_index is None or selected_style_index < 0:
        raise gr.Error("Please select a beard style")
    
    if not API_KEY:
        raise gr.Error("API key not configured. Set GOOGLE_AI_API_KEY environment variable.")
    
    styles = load_beard_styles()
    if selected_style_index >= len(styles):
        raise gr.Error("Invalid beard style selection")
    
    selected_style = styles[selected_style_index]
    
    progress(0.1, desc="Preparing images...")
    
    # Load images with PIL
    user_img = Image.open(user_image)
    style_img = Image.open(selected_style["path"])
    
    progress(0.3, desc="Sending to AI...")
    
    prompt = "Apply the beard style from the second image to the person in the first image. Make it look realistic and natural, maintaining the person's facial features, skin tone, and lighting. The result should look like a real photograph."
    
    try:
        client = genai.Client(api_key=API_KEY)
        
        progress(0.5, desc="Generating preview...")
        
        response = client.models.generate_content(
            model="gemini-3-pro-image-preview",
            contents=[
                prompt,
                user_img,
                style_img,
            ],
            config=types.GenerateContentConfig(
                response_modalities=["TEXT", "IMAGE"],
            )
        )
        
        progress(0.9, desc="Processing result...")
        
        # Extract generated image from response
        for part in response.candidates[0].content.parts:
            if part.inline_data is not None:
                # Save the generated image
                result_img = part.as_image()
                with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmp:
                    result_img.save(tmp.name)
                    return tmp.name
        
        raise gr.Error("No image in API response. The model may have returned text only.")
        
    except Exception as e:
        raise gr.Error(f"API request failed: {str(e)}")

# Custom CSS for dark theme and better styling
CUSTOM_CSS = """
.gradio-container {
    max-width: 1200px !important;
    margin: auto !important;
}
.style-card {
    cursor: pointer;
    transition: all 0.2s ease;
    border-radius: 12px;
    overflow: hidden;
}
.style-card:hover {
    transform: scale(1.05);
    box-shadow: 0 4px 20px rgba(255,255,255,0.1);
}
.selected-style {
    border: 3px solid #10b981 !important;
    box-shadow: 0 0 20px rgba(16, 185, 129, 0.4) !important;
}
.generate-btn {
    background: linear-gradient(135deg, #10b981 0%, #059669 100%) !important;
    font-size: 1.1rem !important;
    padding: 12px 32px !important;
}
.generate-btn:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 20px rgba(16, 185, 129, 0.4);
}
.result-image {
    border-radius: 16px;
    overflow: hidden;
}
"""

def create_ui():
    """Create the Gradio interface."""
    styles = load_beard_styles()
    
    with gr.Blocks(title="Beard Style Selector") as app:
        
        # State to track selected style
        selected_index = gr.State(value=-1)
        
        gr.Markdown(
            """
            # 🧔 Beard Style Selector
            Upload your photo, choose a beard style, and see how it looks on you!
            """,
            elem_classes=["text-center"]
        )
        
        with gr.Row(equal_height=True):
            # Left column - User photo upload
            with gr.Column(scale=1):
                gr.Markdown("### 📸 Your Photo")
                user_image = gr.Image(
                    label="Upload your photo",
                    type="filepath",
                    height=300,
                    sources=["upload", "clipboard"],
                )
            
            # Right column - Beard style selection
            with gr.Column(scale=2):
                gr.Markdown("### ✂️ Choose a Style")
                
                # Create gallery of beard styles
                style_gallery = gr.Gallery(
                    value=[(s["path"], s["name"]) for s in styles],
                    label="Beard Styles",
                    columns=5,
                    rows=1,
                    height=200,
                    object_fit="cover",
                    allow_preview=False,
                    show_label=False,
                )
                
                selected_style_name = gr.Markdown(
                    value="*Click a style to select it*",
                    elem_classes=["text-center"]
                )
        
        # Generate button
        with gr.Row():
            with gr.Column(scale=1):
                pass
            with gr.Column(scale=1):
                generate_btn = gr.Button(
                    "✨ Generate Preview",
                    variant="primary",
                    size="lg",
                    elem_classes=["generate-btn"],
                    interactive=False
                )
            with gr.Column(scale=1):
                pass
        
        # Result section
        gr.Markdown("### 🎯 Result")
        with gr.Row():
            with gr.Column(scale=1):
                pass
            with gr.Column(scale=2):
                result_image = gr.Image(
                    label="Generated Preview",
                    type="filepath",
                    height=400,
                    elem_classes=["result-image"],
                )
            with gr.Column(scale=1):
                pass
        
        # Event handlers
        def on_style_select(evt: gr.SelectData):
            """Handle beard style selection."""
            idx = evt.index
            styles = load_beard_styles()
            if 0 <= idx < len(styles):
                return idx, f"**Selected:** {styles[idx]['name']}", gr.update(interactive=True)
            return -1, "*Click a style to select it*", gr.update(interactive=False)
        
        def check_ready(user_img, style_idx):
            """Enable generate button when both inputs are ready."""
            ready = user_img is not None and style_idx >= 0
            return gr.update(interactive=ready)
        
        style_gallery.select(
            fn=on_style_select,
            outputs=[selected_index, selected_style_name, generate_btn]
        )
        
        user_image.change(
            fn=check_ready,
            inputs=[user_image, selected_index],
            outputs=[generate_btn]
        )
        
        generate_btn.click(
            fn=generate_preview,
            inputs=[user_image, selected_index],
            outputs=[result_image]
        )
    
    return app

if __name__ == "__main__":
    app = create_ui()
    app.launch(
        server_name="127.0.0.1",
        server_port=7862,
        share=False,
        inbrowser=True,
        theme=gr.themes.Soft(
            primary_hue="emerald",
            neutral_hue="slate",
        ),
        css=CUSTOM_CSS,
    )
