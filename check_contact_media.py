import re
import os

with open('contact.html', 'r', encoding='utf-8') as fp:
    content = fp.read()

print('=== IMAGES IN CONTACT.HTML ===')
imgs = re.findall(r'<img[^>]+src=["\']([^"\']+)["\']', content, re.IGNORECASE)
for img in set(imgs):
    exists = os.path.exists(img)
    print(f'Image: {img} | Exists: {exists}')

print('\n=== MAP IFRAMES IN CONTACT.HTML ===')
iframes = re.findall(r'<iframe[^>]+src=["\']([^"\']+)["\']', content, re.IGNORECASE)
for ifr in set(iframes):
    print(f'Map Iframe URL: {ifr}')
