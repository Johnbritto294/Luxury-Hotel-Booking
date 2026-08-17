import glob
import re

phrases = [
    'Book a Stay',
    'Book A Stay',
    'Book Stay',
    'Check Availability',
    'Offers & Packages',
    'Offers and Packages',
    'Manage Booking',
    'Group Reservations',
    'Group Reservation',
    'Private Events',
    'Private Event'
]

html_files = glob.glob('*.html')

for f in html_files:
    with open(f, 'r', encoding='utf-8') as fp:
        content = fp.read()
        
    modified = False
    
    # 1. Regex search for <a> or <button> tags containing these phrases
    for phrase in phrases:
        pattern = re.compile(r'(<a\s+[^>]*href=["\'])[^"\']*([^"\']*["\'][^>]*>.*?' + re.escape(phrase) + r'.*?</a>)', re.IGNORECASE | re.DOTALL)
        if pattern.search(content):
            content = pattern.sub(r'\1 404.html \2', content)
            # Fix space if inserted: href=" 404.html " -> href="404.html"
            content = content.replace('href=" 404.html "', 'href="404.html"')
            content = content.replace("href=' 404.html '", "href='404.html'")
            modified = True
            
    # Also check if button has onclick="location.href=..." or similar
    for phrase in phrases:
        pattern2 = re.compile(r'(<button\s+[^>]*onclick=["\'])[^"\']*([^"\']*["\'][^>]*>.*?' + re.escape(phrase) + r'.*?</button>)', re.IGNORECASE | re.DOTALL)
        if pattern2.search(content):
            content = pattern2.sub(r'\1window.location.href=\'404.html\';\2', content)
            modified = True

    if modified:
        with open(f, 'w', encoding='utf-8') as fp:
            fp.write(content)
        print('Updated buttons to 404 in:', f)
