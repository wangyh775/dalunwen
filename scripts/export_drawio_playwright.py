import os
import sys
from playwright.sync_api import sync_playwright

def export_drawio_to_png(xml_path, out_png_path):
    with open(xml_path, 'r', encoding='utf-8') as f:
        xml_content = f.read()
    
    # Remove newlines for JSON embedding
    xml_oneline = xml_content.replace('\n', '').replace('\r', '')
    # Escape for JSON string
    xml_escaped = xml_oneline.replace('\\', '\\\\').replace('"', '\\"')
    
    html_parts = []
    html_parts.append('<!DOCTYPE html><html><head><meta charset="UTF-8">')
    html_parts.append('<script src="https://viewer.diagrams.net/js/viewer-static.min.js"></script>')
    html_parts.append('<style>body{margin:0;padding:20px;background:#ffffff;}</style>')
    html_parts.append('</head><body>')
    html_parts.append('<div class="mxgraph" style="max-width:100%;border:1px solid transparent;" ')
    html_parts.append('data-mxgraph="{&quot;highlight&quot;:&quot;#0000ff&quot;,&quot;nav&quot;:true,&quot;resize&quot;:true,&quot;toolbar&quot;:&quot;&quot;,&quot;xml&quot;:&quot;')
    html_parts.append(xml_escaped)
    html_parts.append('&quot;}"></div>')
    html_parts.append('</body></html>')
    
    html_content = ''.join(html_parts)
    
    temp_html = 'temp_drawio_render.html'
    with open(temp_html, 'w', encoding='utf-8') as f:
        f.write(html_content)
        
    print("Rendering Draw.io via Playwright Chromium...")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(device_scale_factor=2)
        page.goto('file:///' + os.path.abspath(temp_html))
        page.wait_for_timeout(5000)
        
        elem = page.query_selector('.mxgraph')
        if not elem:
            elem = page.locator('body')
        
        os.makedirs(os.path.dirname(out_png_path), exist_ok=True)
        elem.screenshot(path=out_png_path)
        browser.close()
        
    if os.path.exists(temp_html):
        os.remove(temp_html)
        
    print('Successfully exported PNG to: ' + out_png_path)

if __name__ == '__main__':
    xml_p = 'Figure/diagram/高温3D打印机_系统总体构成图_五层架构.drawio'
    out_p = 'latex/fig/chapter2/系统组成图_四扇区.png'
    export_drawio_to_png(xml_p, out_p)
