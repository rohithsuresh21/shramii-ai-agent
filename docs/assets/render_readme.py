"""Render the README illustrations from project structure and a real mock-mode run."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from shramii.config import Settings
from shramii.factory import create_system
from shramii.fixtures import SLOTS, TECHNICIANS

ROOT = Path(__file__).resolve().parent
FONT_ROOT = Path("/usr/share/fonts/truetype/artifacts")
BG = "#0C1723"
PANEL = "#142637"
LINE = "#294456"
INK = "#ECF6F3"
MUTED = "#9BB3BE"
ACCENT = "#6BE6C5"
WARM = "#F9C575"
WHITE = "#F5F8F7"
DARK = "#172C38"


def font(size, weight="regular", mono=False):
    files = (
        ["dm-mono/DMMono_400Regular.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"]
        if mono
        else [
            "space-grotesk/SpaceGrotesk_700Bold.ttf"
            if weight == "bold"
            else "space-grotesk/SpaceGrotesk_400Regular.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
            if weight == "bold"
            else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ]
    )
    for filename in files:
        path = Path(filename)
        if not path.is_absolute():
            path = FONT_ROOT / path
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default(size=size)


def text(draw, xy, value, size=26, fill=INK, weight="regular", mono=False, anchor=None):
    draw.text(xy, value, font=font(size, weight, mono), fill=fill, anchor=anchor)


def box(draw, xy, fill=PANEL, outline=LINE, radius=18, width=2):
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)


def arrow(draw, a, b, color=ACCENT, width=3):
    draw.line((a, b), fill=color, width=width)
    x, y = b
    if abs(b[0] - a[0]) > abs(b[1] - a[1]):
        sign = 1 if b[0] > a[0] else -1
        draw.polygon([(x, y), (x - sign * 11, y - 7), (x - sign * 11, y + 7)], fill=color)
    else:
        sign = 1 if b[1] > a[1] else -1
        draw.polygon([(x, y), (x - 7, y - sign * 11), (x + 7, y - sign * 11)], fill=color)


def hero():
    im = Image.new("RGB", (1440, 520), BG)
    d = ImageDraw.Draw(im)
    for x in range(40, 1440, 40):
        d.line((x, 0, x, 520), fill="#102130", width=1)
    for y in range(0, 520, 40):
        d.line((0, y, 1440, y), fill="#102130", width=1)
    d.rectangle((0, 0, 11, 520), fill=ACCENT)
    text(d, (64, 58), "SERVICE OPERATIONS / VOICE WORKFLOW", 22, ACCENT, "bold")
    text(d, (57, 120), "shramii.", 105, INK, "bold")
    text(d, (66, 267), "Every conversation.", 38, INK, "bold")
    text(d, (66, 315), "One verified outcome.", 38, INK, "bold")
    text(d, (68, 411), "Bilingual agents • grounded answers • safe scheduling", 22, MUTED)
    # Concept diagram; not a screenshot.
    x, y = 840, 70
    box(d, (x, y, 1368, 450), "#112333", "#33516A", 26)
    text(d, (x + 25, y + 23), "CONVERSATION → TRANSACTION", 21, MUTED, "bold")
    box(d, (x + 25, y + 65, 1343, y + 143), "#1A3446", "#365468", 12)
    for i, h in enumerate([10, 23, 35, 17, 32, 48, 24, 13, 36, 22, 12]):
        x0 = x + 45 + i * 10
        d.rounded_rectangle((x0, y + 104 - h / 2, x0 + 5, y + 104 + h / 2), radius=2, fill=ACCENT)
    text(d, (x + 176, y + 80), "Reschedule visit", 25, INK, "bold")
    text(d, (x + 176, y + 112), "customer input", 19, MUTED)
    arrow(d, (1104, y + 145), (1104, y + 162))
    box(d, (x + 25, y + 166, 1343, y + 240), "#182C3C", "#365468", 12)
    text(d, (x + 45, y + 180), "{ intent: reschedule }", 24, ACCENT, mono=True)
    text(d, (x + 45, y + 211), "validated state", 19, MUTED)
    arrow(d, (1104, y + 242), (1104, y + 259))
    box(d, (x + 25, y + 264, 1343, y + 347), "#183D3C", "#4B9E8E", 12)
    d.ellipse((x + 46, y + 285, x + 82, y + 321), fill=ACCENT)
    d.line((x + 54, y + 303, x + 63, y + 312, x + 75, y + 292), fill=BG, width=4)
    text(d, (x + 100, y + 280), "Slot committed", 25, INK, "bold")
    text(d, (x + 100, y + 313), "verified response ready", 19, MUTED)
    im.save(ROOT / "readme-hero.png", optimize=True)


def run_scenario():
    system = create_system(Settings(provider="mock", storage="memory"))
    state, _ = system.start("B001")
    before = system.store.schedule()
    state = system.turn(state, "3")
    state = system.turn(state, "problem: not cooling; landmark: school; 2 PM")
    return before, system.store.schedule(), state["outcome"]


def schedule_grid(draw, x, y, schedule, changed=()):
    data = {(v["technician_id"], v["slot"]): v["booking_id"] for v in schedule}
    cell_w, cell_h = 118, 58
    for i, slot in enumerate(SLOTS):
        text(draw, (x + 108 + i * cell_w + 55, y + 20), slot, 20, MUTED, mono=True, anchor="mm")
    for i, tech in enumerate(TECHNICIANS):
        text(draw, (x + 7, y + 58 + i * cell_h + 23), tech, 22, INK, "bold")
        for j, slot in enumerate(SLOTS):
            key = (tech, slot)
            val = data.get(key, "—")
            px, py = x + 108 + j * cell_w, y + 58 + i * cell_h
            active = key in changed
            box(
                draw,
                (px, py, px + 108, py + 47),
                "#183D3C" if active else "#203344",
                ACCENT if active else LINE,
                radius=8,
            )
            text(
                draw,
                (px + 54, py + 23),
                val.replace("WL-", ""),
                21,
                ACCENT if active else INK,
                "bold",
                anchor="mm",
            )


def scenario():
    before, after, outcome = run_scenario()
    if outcome.status != "rescheduled":
        raise RuntimeError("The scenario no longer matches the README.")
    im = Image.new("RGB", (1440, 770), BG)
    d = ImageDraw.Draw(im)
    text(d, (48, 36), "A BOOKING CHANGE, IN PRACTICE", 25, ACCENT, "bold")
    text(d, (48, 79), "One request. Two schedule changes.", 44, INK, "bold")
    text(d, (49, 139), "Booking B001 requests 2 PM after choosing reschedule.", 25, MUTED)
    box(d, (48, 200, 686, 500), PANEL, LINE, radius=20)
    box(d, (754, 200, 1392, 500), PANEL, LINE, radius=20)
    text(d, (72, 222), "BEFORE", 24, MUTED, "bold")
    text(d, (778, 222), "AFTER", 24, ACCENT, "bold")
    schedule_grid(d, 71, 255, before, (("T01", "09:00"),))
    schedule_grid(d, 777, 255, after, (("T01", "09:00"), ("T03", "14:00")))
    arrow(d, (700, 347), (740, 347), ACCENT, 4)
    box(d, (48, 525, 1392, 659), "#173A39", "#448E81", 19)
    text(d, (73, 546), "VERIFIED RESPONSE", 20, ACCENT, "bold")
    text(d, (74, 582), outcome.response_text, 36, INK, "bold")
    text(d, (780, 549), "T03 / 14:00", 24, ACCENT, mono=True)
    text(d, (780, 592), f"{outcome.allocated_waitlist} takes T01 / 09:00", 24, INK)
    text(
        d,
        (49, 701),
        "Actual mock-mode execution • fictional bookings • not a screenshot",
        22,
        MUTED,
    )
    text(d, (1391, 701), "shramii.", 24, INK, "bold", anchor="ra")
    im.save(ROOT / "readme-scenario.png", optimize=True)


def architecture():
    im = Image.new("RGB", (1440, 880), WHITE)
    d = ImageDraw.Draw(im)
    text(d, (48, 36), "SYSTEM ARCHITECTURE", 25, "#147D6C", "bold")
    text(d, (48, 77), "Interpretation is not execution.", 44, DARK, "bold")
    text(d, (48, 136), "LangGraph coordinates state; PostgreSQL owns the booking.", 26, "#506B73")
    for x, heading, desc in [
        (48, "Customer input", "DTMF / Hindi / English"),
        (514, "Calling + detail", "Routing, validated extraction"),
        (980, "Decision agent", "Deterministic operation"),
    ]:
        box(d, (x, 211, x + 412, 336), "#E7EFED", "#BAD1CC", 18)
        text(d, (x + 22, 229), heading, 32, DARK, "bold")
        text(d, (x + 22, 282), desc, 23, "#506B73")
    arrow(d, (464, 273), (507, 273), "#147D6C")
    arrow(d, (930, 273), (973, 273), "#147D6C")
    # Supporting services aligned with the node they support.
    box(d, (48, 391, 460, 543), "#FFFFFF", "#B8C8CE", 18)
    text(d, (70, 409), "Response envelope", 29, DARK, "bold")
    text(d, (70, 456), "Verified text → optional TTS", 23, "#506B73")
    text(d, (70, 490), "Unknown / urgent → human", 23, "#506B73")
    box(d, (514, 391, 926, 543), "#FFFFFF", "#B8C8CE", 18)
    text(d, (536, 409), "Language + knowledge", 28, DARK, "bold")
    text(d, (536, 456), "Gemini / Ollama / mock", 23, "#506B73")
    text(d, (536, 490), "Approved bilingual FAQ", 23, "#506B73")
    box(d, (980, 391, 1392, 543), "#D9EAE6", "#8EB8AC", 18)
    text(d, (1002, 409), "PostgreSQL", 29, DARK, "bold")
    text(d, (1002, 456), "Lock • validate • reserve", 23, "#506B73")
    text(d, (1002, 490), "Atomic waitlist assignment", 23, "#506B73")
    arrow(d, (720, 338), (720, 383), "#147D6C")
    arrow(d, (1186, 338), (1186, 383), "#147D6C")
    # Output route separated below the controls.
    d.line((1186, 549, 1186, 581, 254, 581, 254, 549), fill="#147D6C", width=3)
    arrow(d, (254, 581), (254, 549), "#147D6C")
    text(d, (720, 595), "committed outcome", 22, "#147D6C", "bold", anchor="ma")
    box(d, (48, 646, 1392, 799), DARK, DARK, 18)
    text(d, (73, 669), "OPERATIONAL RECORD", 23, ACCENT, "bold")
    text(d, (73, 716), "MongoDB", 36, INK, "bold")
    text(d, (300, 723), "Transcripts • extraction • outcomes", 25, MUTED)
    text(d, (1001, 716), "LangSmith", 31, INK, "bold")
    text(d, (1002, 758), "Optional run tracing", 20, MUTED)
    im.save(ROOT / "readme-architecture.png", optimize=True)


if __name__ == "__main__":
    hero()
    scenario()
    architecture()
