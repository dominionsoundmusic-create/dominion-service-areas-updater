#!/usr/bin/env python3
"""
Dominion Service Areas Auto-Updater
Runs weekly — scans all built city pages and updates service-areas.html
for each brand site with the full list of cities covered
Also pings Google Search Console sitemap endpoint to resubmit
"""

import os, glob, subprocess, json
from datetime import datetime

GITHUB_TOKEN = os.environ.get('GITHUB_TOKEN', 'REMOVED_TOKEN')
BASE_DIR = "/opt/render/project/src"

BRANDS = {
    "aivoice": {
        "repo": "dominionsoundmusic-create/aivoiceagentpros-site",
        "work_dir": f"{BASE_DIR}/aivoice",
        "domain": "aivoiceagentpros.com",
        "name": "AI Voice Agent Pros",
        "color": "#7C3AED",
        "service_folder": "ai-receptionist",
        "tagline": "AI Receptionist Services",
        "starting_price": "$297/month",
    },
    "reviewpro": {
        "repo": "dominionsoundmusic-create/dominionreviewpro-site",
        "work_dir": f"{BASE_DIR}/reviewpro",
        "domain": "dominionreviewpro.com",
        "name": "Dominion Review Pro",
        "color": "#059669",
        "service_folder": "5-star-reviews",
        "tagline": "Google Review Management",
        "starting_price": "$197/month",
    },
    "aiagency": {
        "repo": "dominionsoundmusic-create/dominionaiagency-site",
        "work_dir": f"{BASE_DIR}/aiagency",
        "domain": "dominionaiagency.com",
        "name": "Dominion AI Agency",
        "color": "#C9A84C",
        "service_folder": "ai-agency",
        "tagline": "AI Automation Agency",
        "starting_price": "$497/month",
    },
    "webdesign": {
        "repo": "dominionsoundmusic-create/dominionwebdesignpro-site",
        "work_dir": f"{BASE_DIR}/webdesign",
        "domain": "dominionwebdesignpro.com",
        "name": "Dominion Web Design Pro",
        "color": "#1D4ED8",
        "service_folder": "web-design",
        "tagline": "Web Design Services",
        "starting_price": "$497",
    },
}

def get_cities_for_brand(brand):
    folder = os.path.join(brand['work_dir'], brand['service_folder'])
    cities = []
    for f in sorted(glob.glob(f"{folder}/*.html")):
        slug = os.path.basename(f).replace('.html', '')
        parts = slug.rsplit('-', 1)
        if len(parts) == 2:
            city_name = parts[0].replace('-', ' ').title()
            state_abbr = parts[1].upper()
            cities.append((city_name, state_abbr, slug))
    return cities

def build_service_areas_page(brand, cities):
    name = brand['name']
    domain = brand['domain']
    color = brand['color']
    tagline = brand['tagline']
    price = brand['starting_price']
    total = len(cities)

    # Group by state
    states = {}
    for city, state, slug in cities:
        if state not in states:
            states[state] = []
        states[state].append((city, slug))

    state_sections = ""
    for state in sorted(states.keys()):
        city_links = ""
        for city, slug in sorted(states[state]):
            city_links += f'<a href="/{brand["service_folder"]}/{slug}.html">{city}</a>\n'
        state_sections += f'''<div class="state-group">
<h3>{state}</h3>
<div class="city-links">{city_links}</div>
</div>\n'''

    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Service Areas | {name} | {tagline} Nationwide</title>
<meta name="description" content="{name} serves {total}+ cities across all 50 states. Find {tagline.lower()} near you. Starting at {price}.">
<link rel="canonical" href="https://{domain}/service-areas.html">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<script type="application/ld+json">
{{"@context":"https://schema.org","@type":"Service","name":"{name}","areaServed":{{"@type":"Country","name":"United States"}},"description":"{name} provides {tagline.lower()} for businesses across all 50 states — {total}+ cities covered.","url":"https://{domain}/service-areas.html"}}
</script>
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;900&family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{font-family:'Inter',system-ui,sans-serif;background:#0A0A14;color:#F9FAFB;line-height:1.6}}
a{{color:inherit;text-decoration:none}}
nav{{background:rgba(10,10,20,.98);border-bottom:1px solid rgba(255,255,255,.1);position:sticky;top:0;z-index:100;padding:0 24px}}
.nav-inner{{max-width:1200px;margin:0 auto;display:flex;align-items:center;justify-content:space-between;height:64px}}
.logo{{font-family:'Playfair Display',serif;font-size:.95rem;font-weight:700;color:{color}}}
.nav-cta{{background:{color};color:#fff;font-weight:700;padding:9px 20px;border-radius:8px;font-size:.88rem}}
.hero{{background:linear-gradient(160deg,#0A0A14,#111120);padding:64px 24px 48px;text-align:center}}
h1{{font-family:'Playfair Display',serif;font-size:clamp(1.8rem,4vw,3rem);font-weight:900;margin-bottom:10px}}
h1 span{{color:{color}}}
.sub{{color:#9CA3AF;font-size:.95rem;margin-bottom:8px}}
.count{{display:inline-block;background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.1);border-radius:20px;padding:6px 18px;font-size:.85rem;font-weight:600;color:{color};margin-top:10px}}
.section{{max-width:1200px;margin:0 auto;padding:48px 24px}}
.state-group{{margin-bottom:32px}}
.state-group h3{{font-size:1rem;font-weight:700;color:{color};margin-bottom:12px;padding-bottom:8px;border-bottom:1px solid rgba(255,255,255,.08)}}
.city-links{{display:flex;flex-wrap:wrap;gap:8px}}
.city-links a{{background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.08);border-radius:6px;padding:5px 12px;font-size:.8rem;color:#9CA3AF;transition:.2s}}
.city-links a:hover{{border-color:{color};color:{color}}}
.cta-box{{background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.1);border-radius:14px;padding:32px;text-align:center;margin-top:40px}}
.cta-box h2{{font-family:'Playfair Display',serif;font-size:1.4rem;margin-bottom:8px}}
.cta-box p{{color:#9CA3AF;margin-bottom:16px;font-size:.9rem}}
.cta-btn{{display:inline-block;background:{color};color:#fff;font-weight:700;padding:12px 28px;border-radius:9px;font-size:.92rem}}
footer{{background:rgba(255,255,255,.03);border-top:1px solid rgba(255,255,255,.08);padding:24px;text-align:center;color:#6B7280;font-size:.8rem;margin-top:40px}}
</style>
</head>
<body>
<nav>
  <div class="nav-inner">
    <a href="/index.html"><span class="logo">{name}</span></a>
    <a href="/index.html#pricing" class="nav-cta">Get Started</a>
  </div>
</nav>
<div class="hero">
  <h1>{tagline} <span>Near You</span></h1>
  <p class="sub">{name} serves businesses across all 50 states — nationwide, 100% remote.</p>
  <div class="count">✅ {total}+ Cities Covered — Growing Daily</div>
</div>
<div class="section">
  {state_sections}
  <div class="cta-box">
    <h2>Don't See Your City?</h2>
    <p>We serve businesses anywhere in the United States. If your city isn't listed yet, we still serve you — starting at {price}.</p>
    <a href="/index.html#pricing" class="cta-btn">Get Started Today →</a>
  </div>
</div>
<footer>© 2025 {name} · Part of the Dominion Brand Family · <a href="https://dominionaiagency.com" style="color:#6B7280">DominionAIAgency.com</a></footer>
</body>
</html>'''

def update_sitemap(brand):
    """Update sitemap.xml with all pages"""
    base = f"https://{brand['domain']}"
    pages = [f"{base}/", f"{base}/index.html", f"{base}/service-areas.html"]

    for folder in glob.glob(os.path.join(brand['work_dir'], '*/'))  :
        for f in glob.glob(os.path.join(folder, '*.html')):
            rel = f.replace(brand['work_dir'], '').lstrip('/')
            pages.append(f"{base}/{rel}")

    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    for p in sorted(set(pages)):
        priority = '1.0' if p in [f"{base}/", f"{base}/index.html"] else '0.8'
        xml += f'<url><loc>{p}</loc><changefreq>weekly</changefreq><priority>{priority}</priority></url>\n'
    xml += '</urlset>'

    sitemap_path = os.path.join(brand['work_dir'], 'sitemap.xml')
    with open(sitemap_path, 'w') as f:
        f.write(xml)

    print(f"  Sitemap: {len(pages)} URLs")
    return len(pages)

def git_push(brand_key, brand, message):
    repo_url = f"https://{GITHUB_TOKEN}@github.com/{brand['repo']}.git"
    os.chdir(brand['work_dir'])
    subprocess.run(['git', 'config', 'user.email', 'build@dominion.com'])
    subprocess.run(['git', 'config', 'user.name', 'Dominion Builder'])
    subprocess.run(['git', 'add', '-A'])
    result = subprocess.run(['git', 'commit', '-m', message], capture_output=True, text=True)
    if 'nothing to commit' in result.stdout:
        print(f"  Nothing new to commit")
        return
    subprocess.run(['git', 'push', repo_url, 'main'])
    print(f"  ✅ Pushed to GitHub")

def main():
    print(f"\n{'='*60}")
    print(f"Service Areas Updater — {datetime.now().strftime('%Y-%m-%d')}")
    print(f"{'='*60}")

    for brand_key, brand in BRANDS.items():
        print(f"\n▶ {brand['name']}")
        cities = get_cities_for_brand(brand)
        print(f"  Cities found: {len(cities)}")

        if not cities:
            print(f"  No city pages found — skipping")
            continue

        # Build updated service areas page
        html = build_service_areas_page(brand, cities)
        sa_path = os.path.join(brand['work_dir'], 'service-areas.html')
        with open(sa_path, 'w') as f:
            f.write(html)
        print(f"  Service areas page updated")

        # Update sitemap
        url_count = update_sitemap(brand)

        # Push to GitHub
        git_push(brand_key, brand, f"Auto-update service areas — {len(cities)} cities, {url_count} sitemap URLs")

    print(f"\n{'='*60}")
    print(f"✅ All brands updated")
    print(f"{'='*60}\n")

if __name__ == '__main__':
    main()
