import os
import logging
from PIL import Image
from tqdm import tqdm
import argparse

# --- Configuration Defaults ---
DEFAULT_WIDTH = 800
DEFAULT_OUTPUT = "resized_images"
DEFAULT_INPUT = "original_images"
DEFAULT_FORMAT = None  # Example: "JPEG" or "PNG"
DEFAULT_QUALITY = 85   # Compression quality (for JPEG/WebP)

# --- Setup Logging ---
logging.basicConfig(filename="resize_log.txt", level=logging.INFO,
                    format="%(asctime)s - %(levelname)s - %(message)s")

def resize_images(input_dir, output_dir, target_width, convert_format=None, quality=85):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # Collect all image files recursively
    image_files = []
    for root, _, files in os.walk(input_dir):
        for file in files:
            if file.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.gif', '.webp')):
                image_files.append(os.path.join(root, file))

    if not image_files:
        print("⚠️ No images found in the input directory.")
        return

    print(f"🔧 Found {len(image_files)} image(s). Starting resize process...\n")

    # Process images with progress bar
    for input_path in tqdm(image_files, desc="Resizing Images", unit="img"):
        filename = os.path.basename(input_path)
        output_path = os.path.join(output_dir, filename)

        try:
            with Image.open(input_path) as img:
                # Calculate new height maintaining aspect ratio
                width_percent = target_width / float(img.size[0])
                target_height = int((float(img.size[1]) * float(width_percent)))

                img_resized = img.resize((target_width, target_height), Image.LANCZOS)

                # Convert format if requested
                if convert_format:
                    # Adjust extension
                    base_name, _ = os.path.splitext(output_path)
                    output_path = f"{base_name}.{convert_format.lower()}"

                    # Convert image mode if needed (e.g., PNG with alpha to JPEG)
                    if convert_format.upper() == "JPEG" and img_resized.mode in ("RGBA", "P"):
                        img_resized = img_resized.convert("RGB")

                # Save image with compression if applicable
                img_resized.save(output_path, format=convert_format, quality=quality)
                logging.info(f"Resized: {input_path} → {output_path}")

        except Exception as e:
            logging.error(f"Failed: {input_path} — {e}")
            print(f"❌ Error resizing {filename}: {e}")

    print(f"\n✅ Done! All resized images saved in '{output_dir}'.")
    print("🪶 Log saved to 'resize_log.txt'.")

# --- Command-Line Support ---
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Resize and optionally convert multiple images.")
    parser.add_argument("-i", "--input", default=DEFAULT_INPUT, help="Input folder path")
    parser.add_argument("-o", "--output", default=DEFAULT_OUTPUT, help="Output folder path")
    parser.add_argument("-w", "--width", type=int, default=DEFAULT_WIDTH, help="Target width in pixels")
    parser.add_argument("-f", "--format", default=DEFAULT_FORMAT, help="Convert to format (e.g., JPEG, PNG, WEBP)")
    parser.add_argument("-q", "--quality", type=int, default=DEFAULT_QUALITY, help="Output quality (1-100)")

    args = parser.parse_args()

    if not os.path.exists(args.input):
        os.makedirs(args.input)
        print(f"📁 Folder '{args.input}' created. Please add images and re-run the script.")
    else:
        resize_images(args.input, args.output, args.width, args.format, args.quality)
