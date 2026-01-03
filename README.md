# Beard Style Selector

A simple app that lets you preview how different beard styles would look on you using AI image generation.

![Python](https://img.shields.io/badge/Python-3.9+-blue)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)

## Features

- Upload your photo
- Choose from various beard styles
- AI generates a realistic preview of you with the selected beard
- Download the result

## Prerequisites

- Python 3.9 or higher
- A Google AI Studio API key

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/beard-style-selector.git
cd beard-style-selector
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Get your API key

1. Go to [Google AI Studio](https://aistudio.google.com/apikey)
2. Create a new API key
3. Copy the key

### 4. Set your API key

**Windows (PowerShell):**
```powershell
$env:GOOGLE_AI_API_KEY="your_api_key_here"
```

**Windows (Command Prompt):**
```cmd
set GOOGLE_AI_API_KEY=your_api_key_here
```

**macOS / Linux:**
```bash
export GOOGLE_AI_API_KEY="your_api_key_here"
```

### 5. Run the app

```bash
python app.py
```

The app will open in your browser at `http://127.0.0.1:7862`

## Adding New Beard Styles

Simply add new images to the `beard_styles/` folder and restart the app. 

- Supported formats: PNG, JPG, JPEG, WEBP
- Naming convention: `beard_style_name.png` (e.g., `beard_full.png` becomes "Full")
- Optional: Add custom display names in `beard_styles.json`

## Project Structure

```
beard-style-selector/
├── app.py              # Main application
├── requirements.txt    # Python dependencies
├── beard_styles.json   # Optional display names for styles
├── beard_styles/       # Beard style images
│   ├── beard_chin_strap.png
│   ├── beard_garibaldi.png
│   ├── beard_goatee.png
│   ├── beard_short_boxed.png
│   └── beard_van_dyke.png
└── README.md
```

## License

MIT
