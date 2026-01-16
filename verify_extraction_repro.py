import os
import sys
from dotenv import load_dotenv
from src.extractor import DocumentExtractor

# Load environment variables
load_dotenv()

api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    # Try looking in parent dirs or just fail
    print("Error: GROQ_API_KEY not found in environment.")
    sys.exit(1)

extractor = DocumentExtractor(api_key=api_key, provider="groq")

# Path to the uploaded image (using the artifact path)
image_path = r"C:/Users/ramag/.gemini/antigravity/brain/1b049200-1e18-4110-b613-a6b46c07e8e2/uploaded_image_0_1768494041235.png"

if not os.path.exists(image_path):
    print(f"Error: Image not found at {image_path}")
    sys.exit(1)

with open(image_path, "rb") as f:
    image_bytes = f.read()

print("Analyzing image...")
# Run with default prompt (no custom fields)
result = extractor.analyze_image(image_bytes, custom_fields=[])

import json
print(json.dumps(result, indent=2))
