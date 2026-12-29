import json

import streamlit as st


def speak_widget(text: str, language: str):
    """Optional browser TTS; only validated response text reaches this widget."""
    payload = json.dumps(
        {"text": text, "lang": "hi-IN" if language == "hi" else "en-IN"}, ensure_ascii=True
    ).replace("<", "\\u003c")
    st.iframe(
        f"""
    <button id="speak" style="font:14px system-ui;padding:8px 14px;border:1px solid #a1a1aa;border-radius:6px;background:#fafafa;color:#18181b;cursor:pointer">▶ Speak reply</button>
    <span id="status" style="font:12px system-ui;color:#777;margin-left:8px"></span>
    <script>
    const payload = {payload};
    document.getElementById("speak").onclick = () => {{
      const status = document.getElementById("status");
      if (!("speechSynthesis" in window)) {{status.textContent="Speech synthesis unavailable"; return;}}
      const u = new SpeechSynthesisUtterance(payload.text);
      u.lang=payload.lang;
      const voice=speechSynthesis.getVoices().find(v=>v.lang.toLowerCase().startsWith(payload.lang.slice(0,2)));
      if (voice) u.voice=voice;
      u.onerror=()=>status.textContent="Speech failed or voice unavailable";
      u.onend=()=>status.textContent="";
      status.textContent="Speaking";
      speechSynthesis.cancel();
      speechSynthesis.speak(u);
    }};
    </script>
    """,
        height=50,
    )
