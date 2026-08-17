import os
import re
import urllib.request
import hashlib
from PIL import Image

workspace_dir = r"c:\Users\jason\OneDrive - Stackly\Desktop\hotel"
img_dir = os.path.join(workspace_dir, "images")
os.makedirs(img_dir, exist_ok=True)

# Find all HTML files
html_files = [os.path.join(workspace_dir, f) for f in os.listdir(workspace_dir) if f.endswith(".html")]

# Regex to capture unsplash URLs and image filenames
url_pattern = re.compile(r'https://images\.unsplash\.com/[^\s\'"\)>]+')
local_img_pattern = re.compile(r'[\'"]([^\s\'"\)>]+\.(?:png|jpg|jpeg))[\'"]', re.IGNORECASE)

url_map = {}

print(f"Scanning {len(html_files)} HTML files for images...")

for filepath in html_files:
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()
    
    # Unsplash URLs
    matches = url_pattern.findall(content)
    for u in matches:
        # Normalize URL by removing quality params to get base high res for downloading
        if u not in url_map:
            # Generate deterministic short filename based on MD5
            url_hash = hashlib.md5(u.encode('utf-8')).hexdigest()[:10]
            filename = f"hotel_img_{url_hash}.webp"
            url_map[u] = filename

print(f"Found {len(url_map)} unique Unsplash image URLs to process.")

headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}

for url, filename in url_map.items():
    output_path = os.path.join(img_dir, filename)
    rel_path = f"images/{filename}"
    
    temp_download = output_path + ".tmp"
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=15) as response, open(temp_download, 'wb') as out_file:
            out_file.write(response.read())
        
        # Process and compress with Pillow to WebP <= 100 KB
        with Image.open(temp_download) as img:
            img = img.convert("RGB")
            
            # Start with max dimension of 1000px
            max_dim = 1000
            if max(img.size) > max_dim:
                img.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
            
            # Quality loop to ensure <= 100 KB (102,400 bytes)
            quality = 85
            img.save(output_path, "WEBP", quality=quality, optimize=True)
            
            while os.path.getsize(output_path) > 100 * 1024 and quality > 15:
                quality -= 10
                img.save(output_path, "WEBP", quality=quality, optimize=True)
            
            # If still > 100 KB, resize further
            while os.path.getsize(output_path) > 100 * 1024 and max_dim > 300:
                max_dim -= 150
                img.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
                img.save(output_path, "WEBP", quality=quality, optimize=True)
                
            final_size_kb = os.path.getsize(output_path) / 1024
            print(f"Compressed {filename}: {final_size_kb:.1f} KB (quality={quality})")
            
        if os.path.exists(temp_download):
            os.remove(temp_download)
            
    except Exception as e:
        print(f"Error processing {url}: {e}")
        if os.path.exists(temp_download):
            os.remove(temp_download)

# Now update all HTML files
print("Updating references in HTML files...")
for filepath in html_files:
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()
    
    updated_content = content
    for original_url, filename in url_map.items():
        updated_content = updated_content.replace(original_url, f"images/{filename}")
    
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(updated_content)

print("All HTML files updated successfully!")
