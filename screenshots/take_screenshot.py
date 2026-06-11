"""Generate a dashboard screenshot PNG from the HTML template."""

from playwright.sync_api import sync_playwright
from pathlib import Path

def main():
    html_path = Path(__file__).parent / "generate_screenshot.html"
    output_path = Path(__file__).parent / "dashboard_overview.png"
    synaptalogic_path = Path(__file__).parent.parent.parent / "synaptalogic-website" / "screenshots" / "smart-sales-dashboard.png"
    
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 720})
        page.goto(f"file:///{html_path.resolve().as_posix()}")
        page.wait_for_timeout(500)
        
        # Save to project screenshots
        page.screenshot(path=str(output_path))
        print(f"Saved: {output_path}")
        
        # Also save to synaptalogic website screenshots
        page.screenshot(path=str(synaptalogic_path))
        print(f"Saved: {synaptalogic_path}")
        
        browser.close()

if __name__ == "__main__":
    main()
