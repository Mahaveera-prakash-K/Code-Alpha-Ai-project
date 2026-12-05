import shutil
import subprocess
from pathlib import Path

FRONTEND_DIR = Path(__file__).resolve().parent.parent.parent / "frontend"


def test_frontend_html_accessibility_and_landmarks():
    html = (FRONTEND_DIR / "index.html").read_text(encoding="utf-8")
    assert "<header" in html
    assert "<aside" in html
    assert "<main" in html
    assert '<label for="message-input"' in html
    assert 'role="status"' in html
    assert 'role="log"' in html
    assert 'aria-live="polite"' in html
    assert 'aria-expanded="false"' in html
    assert 'aria-controls="prompts-sidebar"' in html


def test_frontend_css_responsive_and_reduced_motion():
    css = (FRONTEND_DIR / "css" / "style.css").read_text(encoding="utf-8")
    assert "@media (max-width: 840px)" in css
    assert "@media (prefers-reduced-motion: reduce)" in css
    assert ":focus-visible" in css


def test_frontend_js_keyboard_session_and_safe_dom():
    js = (FRONTEND_DIR / "js" / "script.js").read_text(encoding="utf-8")
    assert "innerHTML" not in js
    assert "sessionStorage" in js
    assert 'event.key === "Enter" && !event.shiftKey' in js
    assert "clear-chat-btn" in js
    assert "prompts-toggle" in js
    assert "/chat/reset" in js
    assert "session_id" in js
    assert "response_mode" in js

    node_bin = shutil.which("node")
    if node_bin:
        for script_name in ("config.js", "script.js"):
            proc = subprocess.run(
                [node_bin, "--check", str(FRONTEND_DIR / "js" / script_name)],
                capture_output=True,
                text=True,
                check=False,
            )
            assert proc.returncode == 0, proc.stderr
