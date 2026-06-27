"""
Kenna's Fashion Nova Lookbook — PowerPoint Generator
Luxury editorial style: black / cream / gold palette
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn
from lxml import etree
import copy

# ── Palette ──────────────────────────────────────────────────────────────────
BG        = RGBColor(0x14, 0x13, 0x11)   # near-black
CREAM     = RGBColor(0xF2, 0xEB, 0xD9)   # warm ivory
GOLD      = RGBColor(0xC9, 0xA8, 0x4C)   # champagne gold
GOLD_LT   = RGBColor(0xE8, 0xD5, 0xA3)   # lighter gold
TAUPE     = RGBColor(0x8B, 0x7B, 0x6A)   # warm taupe
PANEL     = RGBColor(0x1E, 0x1C, 0x19)   # slightly lighter panel
WHITE     = RGBColor(0xFF, 0xFF, 0xFF)

# ── Helpers ───────────────────────────────────────────────────────────────────
W = Inches(13.33)
H = Inches(7.5)

def new_prs():
    prs = Presentation()
    prs.slide_width  = W
    prs.slide_height = H
    return prs

def blank_layout(prs):
    return prs.slide_layouts[6]   # completely blank

def fill_bg(slide, color=BG):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color

def add_rect(slide, x, y, w, h, fill_color=None, line_color=None, line_width=Pt(0.75)):
    shape = slide.shapes.add_shape(1, x, y, w, h)   # MSO_SHAPE_TYPE.RECTANGLE = 1
    if fill_color:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill_color
    else:
        shape.fill.background()
    if line_color:
        shape.line.color.rgb = line_color
        shape.line.width = line_width
    else:
        shape.line.fill.background()
    return shape

def add_textbox(slide, text, x, y, w, h,
                font_name="Georgia", font_size=Pt(11),
                bold=False, italic=False,
                color=CREAM, align=PP_ALIGN.LEFT,
                word_wrap=True, line_spacing=None):
    txb = slide.shapes.add_textbox(x, y, w, h)
    tf  = txb.text_frame
    tf.word_wrap = word_wrap
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name  = font_name
    run.font.size  = font_size
    run.font.bold  = bold
    run.font.italic = italic
    run.font.color.rgb = color
    if line_spacing:
        p.line_spacing = line_spacing
    return txb

def add_rich_textbox(slide, lines, x, y, w, h, word_wrap=True):
    """lines = list of dicts: {text, font, size, bold, italic, color, align, space_before}"""
    txb = slide.shapes.add_textbox(x, y, w, h)
    tf  = txb.text_frame
    tf.word_wrap = word_wrap
    first = True
    for line in lines:
        if first:
            p = tf.paragraphs[0]
            first = False
        else:
            p = tf.add_paragraph()
        p.alignment = line.get("align", PP_ALIGN.LEFT)
        if line.get("space_before"):
            p.space_before = line["space_before"]
        run = p.add_run()
        run.text = line.get("text", "")
        run.font.name   = line.get("font",  "Georgia")
        run.font.size   = Pt(line.get("size", 10))
        run.font.bold   = line.get("bold",   False)
        run.font.italic = line.get("italic", False)
        run.font.color.rgb = line.get("color", CREAM)
    return txb

def gold_rule(slide, x, y, w, thickness=Pt(0.5)):
    line = slide.shapes.add_shape(1, x, y, w, thickness)
    line.fill.solid()
    line.fill.fore_color.rgb = GOLD
    line.line.fill.background()
    return line

# ── Data ──────────────────────────────────────────────────────────────────────
MEASUREMENTS = {
    "Height": "5'8\"",
    "Weight": "180 lb",
    "Bust": "37.5\"",
    "Waist": "31\"",
    "Hips": "47\"",
    "Usual Size": "M / L",
    "FN Jeans": "Size 9 (stretchy)  ·  Size 11–13 (non-stretch)",
}

SECTIONS = [
    ("BLAST FEST",          "#FFD700"),
    ("BOAT DAY / VACATION", "#4FC3F7"),
    ("BRUNCH / WINERY",     "#CE93D8"),
    ("DATE NIGHT",          "#EF9A9A"),
    ("CASUAL REWEAR",       "#A5D6A7"),
]

OUTFITS = [
    # ── BLAST FEST ─────────────────────────────────────────────────────────
    {
        "section":   "BLAST FEST",
        "number":    "01",
        "name":      "When We Met Capri Jumpsuit",
        "colorway":  "Ivory",
        "pieces":    ["When We Met Capri Jumpsuit — Ivory", "Cropped halter silhouette, wide-leg capri cut"],
        "shoes":     "Leia Leopard Pumps  OR  Lelin Brown Heels",
        "accessories": "Island Bloom Lariat Necklace (gold tone)",
        "occasion":  "Blast Fest — outdoor main stage, VIP section",
        "hair":      "Sleek high ponytail OR bouncy blowout; sun-kissed bronzer, nude glossy lip",
        "size_rec":  "Size L — jumpsuit; size up if you want more room in the hips",
        "notes":     {
            "buy":   "BUY — ivory is elevated at a festival; leopard heels add personality",
            "skip":  "Skip the sandals here — heels read more intentional",
            "alter": "Consider a safety pin at the waist to cinch if needed",
        },
        "prompt_setting": "outdoor music festival, golden hour sunlight, crowd in background",
        "prompt_hair":    "sleek high ponytail with baby hairs laid",
    },
    {
        "section":   "BLAST FEST",
        "number":    "03",
        "name":      "Happy With You Skirt Set",
        "colorway":  "White",
        "pieces":    ["Happy With You Skirt Set — White", "Crop top + midi skirt co-ord"],
        "shoes":     "Black Cowboy Boots  OR  Brown Patron Studded Cowboy Boots",
        "accessories": "Howdy Honey Cowboy Hat (white/cream) + Bring It Back Boho Belt",
        "occasion":  "Blast Fest — country stage / Western day",
        "hair":      "Long loose waves or braids under the hat; dewy sun-kissed skin, subtle bronzer, pink-nude lip",
        "size_rec":  "Size L in the set — skirt will hug hips beautifully; cowboy hat adjustable",
        "notes":     {
            "buy":   "BUY — this is the standout Blast Fest look; white + cowboy boots = icon",
            "skip":  "—",
            "alter": "Belt cinches the waist perfectly — don't skip the belt",
        },
        "prompt_setting": "outdoor country festival stage, dusty golden field, sunny",
        "prompt_hair":    "long loose beach waves with cowboy hat",
    },
    {
        "section":   "BLAST FEST",
        "number":    "11",
        "name":      "Hazel Animal Print Mesh Jumpsuit",
        "colorway":  "Brown/Black Animal Print",
        "pieces":    ["Hazel Animal Print Mesh Jumpsuit", "Sheer mesh overlay, fitted silhouette"],
        "shoes":     "Leia Leopard Pumps (tonal animal-on-animal moment)",
        "accessories": "Gold hoop earrings + minimal gold chain",
        "occasion":  "Blast Fest — night set, after-dark party stage",
        "hair":      "Short curly blonde wig OR slicked-back bun; smoky bronze eye, glossy nude-brown lip",
        "size_rec":  "Size L — mesh is forgiving but size up for modesty if preferred",
        "notes":     {
            "buy":   "BUY — the mesh + animal print is a bold festival-night statement",
            "skip":  "—",
            "alter": "Wear a seamless nude bodysuit underneath for coverage",
        },
        "prompt_setting": "music festival night stage, neon lights and smoke effects",
        "prompt_hair":    "short curly platinum blonde wig",
    },
    # ── BOAT DAY / VACATION ────────────────────────────────────────────────
    {
        "section":   "BOAT DAY / VACATION",
        "number":    "02",
        "name":      "Brooke Hardware Cutout 2-Piece Bikini & Skirt Set",
        "colorway":  "Rust",
        "pieces":    ["Brooke Hardware Cutout Bikini Top", "Matching high-waist bikini bottom", "Matching wrap skirt"],
        "shoes":     "Flat woven sandals or gold flat thong sandals",
        "accessories": "Gold body chain + oversized cat-eye sunglasses + straw hat",
        "occasion":  "Boat day, beach, resort pool",
        "hair":      "Wet-look coils or tucked braids under straw hat; waterproof mascara, bronzed skin, clear lip gloss",
        "size_rec":  "Bikini size L — rust complements deep skin tones beautifully; skirt ties so fully adjustable",
        "notes":     {
            "buy":   "BUY — rust is YOUR color; the hardware details are luxe",
            "skip":  "—",
            "alter": "If top is gaping, use fashion tape or size up top only",
        },
        "prompt_setting": "luxury yacht deck, ocean background, bright blue sky",
        "prompt_hair":    "wet-look natural coils pulled back",
    },
    {
        "section":   "BOAT DAY / VACATION",
        "number":    "09",
        "name":      "Coastal Crush Crochet Fringe Skirt Set",
        "colorway":  "White/Natural",
        "pieces":    ["Coastal Crush Crochet Fringe Crop Top", "Matching crochet fringe midi skirt"],
        "shoes":     "White Cedar Heels (mule or strappy style)",
        "accessories": "Gold layered necklaces + wicker/raffia bag",
        "occasion":  "Boat day departure, waterfront brunch, vacation dinner",
        "hair":      "Braids or locs piled up in a high bun; natural glam, bronzer, lip liner + gloss",
        "size_rec":  "Size L — crochet has some stretch; fringe adds movement without clinging",
        "notes":     {
            "buy":   "BUY — extremely versatile; pairs with the boat AND brunch sections",
            "skip":  "—",
            "alter": "—",
        },
        "prompt_setting": "waterfront dock at sunset, palm trees, golden light",
        "prompt_hair":    "high bun with loose tendrils, natural glam",
    },
    {
        "section":   "BOAT DAY / VACATION",
        "number":    "10",
        "name":      "Always Delicate Strapless Midi Dress",
        "colorway":  "White / Blue",
        "pieces":    ["Always Delicate Strapless Midi Dress — White/Blue floral or color-block"],
        "shoes":     "White strappy heeled sandals or white flatform wedges",
        "accessories": "Delicate gold jewelry + mini crossbody bag in white or tan",
        "occasion":  "Vacation dinner, island excursion, resort event",
        "hair":      "Sleek low bun with pearl or gold pins; soft bronzed makeup, coral or berry lip",
        "size_rec":  "Size L — strapless needs a good fit at the bust; size up if between sizes; consider fashion tape",
        "notes":     {
            "buy":   "BUY — the white/blue palette is fresh and resort-perfect",
            "skip":  "—",
            "alter": "Add a thin gold belt at the waist to define your silhouette",
        },
        "prompt_setting": "tropical island restaurant, ocean view terrace at sunset",
        "prompt_hair":    "sleek low bun with gold pins",
    },
    # ── BRUNCH / WINERY ───────────────────────────────────────────────────
    {
        "section":   "BRUNCH / WINERY",
        "number":    "04",
        "name":      "Olive Straight Leg + Stone Off-Shoulder Set",
        "colorway":  "Olive / Stone",
        "pieces":    ["Olive straight-leg jeans (FN size 11–13 non-stretch)", "Stone off-shoulder crop top"],
        "shoes":     "White Cedar Heels",
        "accessories": "Gold stacked rings + small gold hoops + neutral tote",
        "occasion":  "Winery outing, upscale brunch, farmers market",
        "hair":      "Voluminous curls or sleek press with side part; warm nude glam, matte lip in terracotta",
        "size_rec":  "Jeans size 11–13 (non-stretch straight leg) + Top size L",
        "notes":     {
            "buy":   "BUY — earthy tones flatter your skin tone; a solid rewear classic",
            "skip":  "—",
            "alter": "White Cedar heels elongate the leg with straight-cut jeans — do not swap for flats",
        },
        "prompt_setting": "vineyard or winery, lush green vines, warm afternoon light",
        "prompt_hair":    "voluminous curls with deep side part",
    },
    {
        "section":   "BRUNCH / WINERY",
        "number":    "12",
        "name":      "Appeal To Me Lace Halter Skirt Set",
        "colorway":  "White",
        "pieces":    ["Appeal To Me Lace Halter Crop Top — White", "Matching lace midi skirt — White"],
        "shoes":     "Black Cowboy Boots",
        "accessories": "Black Cowboy Hat + Bring It Back Boho Belt (black/gold) + small gold earrings",
        "occasion":  "Upscale brunch, winery with a Western-chic edge",
        "hair":      "Long sleek straight or loose waves under the hat; clean dewy makeup, dusty rose lip",
        "size_rec":  "Size L — white lace can run sheer; wear a nude underlay",
        "notes":     {
            "buy":   "BUY — white lace + black boots is a stunning unexpected contrast",
            "skip":  "Skip white shoes here — black boots are the move",
            "alter": "Nude bodysuit underneath is non-negotiable with white lace",
        },
        "prompt_setting": "chic brunch patio, string lights, lush greenery",
        "prompt_hair":    "long sleek straight hair under a black cowboy hat",
    },
    # ── DATE NIGHT ────────────────────────────────────────────────────────
    {
        "section":   "DATE NIGHT",
        "number":    "06",
        "name":      "Taste of Her Mini Dress",
        "colorway":  "Red",
        "pieces":    ["Taste of Her Mini Dress — Red", "Body-con cut, short hem, sleek lines"],
        "shoes":     "Vera Black/Red Heels",
        "accessories": "Black mini clutch + red or gold statement earrings",
        "occasion":  "Date night, birthday dinner, rooftop bar",
        "hair":      "Short curly blonde wig OR sleek wrap style; bold red lip, sharp wing liner, contoured cheeks",
        "size_rec":  "Size L — body-con; goes up if you want breathing room in hips",
        "notes":     {
            "buy":   "BUY — red on your skin tone is everything; the black/red heel is perfect",
            "skip":  "—",
            "alter": "—",
        },
        "prompt_setting": "upscale rooftop restaurant, city lights at night, ambient glow",
        "prompt_hair":    "short curly platinum blonde wig, bold red lip",
    },
    {
        "section":   "DATE NIGHT",
        "number":    "07",
        "name":      "Champagne Wishes Lace Micro Mini Dress",
        "colorway":  "Red",
        "pieces":    ["Champagne Wishes Lace Micro Mini Dress — Red", "Sheer lace overlay, micro hem"],
        "shoes":     "Ayala Gold Heels",
        "accessories": "Gold drop earrings + gold rings + no bag (keep it sleek)",
        "occasion":  "Date night, gala event, birthday",
        "hair":      "Voluminous curls OR glamorous updo; smoky eye, nude-brown lip, highlight on cheekbones",
        "size_rec":  "Size L — lace micro mini; micro hem will be very short at 5'8\" — wear with confidence",
        "notes":     {
            "buy":   "BUY — red lace + gold heels is a show-stopping combo",
            "skip":  "—",
            "alter": "Wear seamless nude undergarment for lace coverage; opt for bike shorts underneath if preferred",
        },
        "prompt_setting": "luxury restaurant interior, candlelight, moody amber lighting",
        "prompt_hair":    "voluminous glamour curls, smoky eye and nude lip",
    },
    {
        "section":   "DATE NIGHT",
        "number":    "08",
        "name":      "Chasing A Dream Embellished Jeans + Lust Over You Bodysuit",
        "colorway":  "Denim / Off-White",
        "pieces":    ["Chasing A Dream Embellished Jeans (FN size 9 if stretchy)", "Lust Over You Off-White Bodysuit"],
        "shoes":     "Gold Heels  OR  Burgundy Vegas Heels",
        "accessories": "Gold layered necklaces + gold rings + small gold clutch",
        "occasion":  "Date night, dinner and dancing, birthday dinner",
        "hair":      "Sleek high ponytail or Hollywood waves; bronzed glam, warm nude lip or berry lip with burgundy heels",
        "size_rec":  "Jeans size 9 (stretchy denim) + Bodysuit size L",
        "notes":     {
            "buy":   "BUY the bodysuit — incredibly versatile. CONSIDER the jeans depending on the embellishment",
            "skip":  "—",
            "alter": "Burgundy heels pair better with gold jewelry than you'd expect — try it",
        },
        "prompt_setting": "upscale lounge, warm low lighting, velvet seating",
        "prompt_hair":    "sleek high ponytail, bronzed glam makeup",
    },
    {
        "section":   "DATE NIGHT",
        "number":    "13",
        "name":      "Alessandra Ruched Ruffle Gown",
        "colorway":  "Burgundy",
        "pieces":    ["Alessandra Ruched Ruffle Gown — Burgundy", "Floor-length, ruched bodice, ruffle hem detail"],
        "shoes":     "Vegas Burgundy Heels (tonal look)",
        "accessories": "Gold drop earrings or diamond studs + thin gold bracelet",
        "occasion":  "Formal date, gala, holiday dinner, birthday celebration",
        "hair":      "Dramatic updo OR long sleek straight; full glam — contour, highlight, bold lip in wine or nude",
        "size_rec":  "Size L — floor-length; at 5'8\" this should hit perfectly; length may need slight hemming if barefoot",
        "notes":     {
            "buy":   "BUY — burgundy gown at your height and proportions is breathtaking",
            "skip":  "—",
            "alter": "Ruched bodice will accommodate your measurements; no alteration needed",
        },
        "prompt_setting": "grand ballroom or upscale restaurant, dramatic lighting, chandeliers",
        "prompt_hair":    "dramatic updo with face-framing tendrils, full glam makeup",
    },
    {
        "section":   "DATE NIGHT",
        "number":    "15",
        "name":      "24 Karat Gold Strapless Jacquard Mini Dress",
        "colorway":  "Gold",
        "pieces":    ["24 Karat Gold Strapless Jacquard Mini Dress", "Structured jacquard fabric, strapless mini"],
        "shoes":     "Gold strappy heels OR nude pointed-toe pumps",
        "accessories": "Diamond or crystal drop earrings + no necklace (let the dress speak)",
        "occasion":  "New Year's Eve, birthday, club, gala",
        "hair":      "Short curly blonde wig (gold-on-gold icon) OR sleek chignon; glam gold-toned eye, nude or champagne lip",
        "size_rec":  "Size L — strapless jacquard is structured; size up if busty for security",
        "notes":     {
            "buy":   "BUY — this is THE look for New Year's / birthday; nothing hits like gold at night",
            "skip":  "—",
            "alter": "Fashion tape at bust is essential with strapless",
        },
        "prompt_setting": "glamorous NYE party or rooftop, champagne, gold confetti, city skyline",
        "prompt_hair":    "short curly platinum blonde wig, gold eye makeup, champagne lip",
    },
    # ── CASUAL REWEAR ─────────────────────────────────────────────────────
    {
        "section":   "CASUAL REWEAR",
        "number":    "05",
        "name":      "Take A Bow Capri Legging",
        "colorway":  "Black",
        "pieces":    ["Take A Bow Capri Legging — Black", "High-waist compression capri"],
        "shoes":     "White sneakers  OR  black chunky sandals  OR  black ankle boots",
        "accessories": "Oversized sunglasses + baseball cap or silk scarf",
        "occasion":  "Casual errands, airport, coffee run, athleisure day",
        "hair":      "Puff / bun / braids or hat over wash-and-go; minimal makeup — tinted moisturizer, mascara, lip balm",
        "size_rec":  "Size L — compression legging; they should feel snug. Pair with: oversized graphic tee, bodysuit, or bralette + hoodie",
        "notes":     {
            "buy":   "BUY — black capri leggings are a wardrobe essential; endlessly rewearable",
            "skip":  "—",
            "alter": "Top suggestions: (1) Black cropped hoodie + white sneakers, (2) White bodysuit + denim jacket, (3) Rust crop tee + gold sandals",
        },
        "prompt_setting": "city street, coffee shop exterior, casual daytime",
        "prompt_hair":    "natural puff or high bun, casual glam",
    },
    {
        "section":   "CASUAL REWEAR",
        "number":    "14",
        "name":      "Living On Edge Denim Pant Set",
        "colorway":  "Black",
        "pieces":    ["Living On Edge Denim Crop Jacket — Black", "Matching denim straight-leg pants — Black"],
        "shoes":     "White sneakers  OR  black heeled boots  OR  gold sandals",
        "accessories": "Gold layered chains + black cap or beret + mini crossbody",
        "occasion":  "Casual day out, brunch, shopping, concert",
        "hair":      "Defined curls OR sleek press; clean everyday makeup, bold brow, neutral lip",
        "size_rec":  "Top: Size L  ·  Pants: Size 11–13 (non-stretch denim) — black denim is slimming and lengthening",
        "notes":     {
            "buy":   "BUY — black denim sets are incredibly versatile; wear together or split as separates",
            "skip":  "—",
            "alter": "Wear the jacket open over a bodysuit for a different look; wear pants alone with a blazer for elevated casual",
        },
        "prompt_setting": "urban street style, city backdrop, daytime",
        "prompt_hair":    "defined natural curls, clean everyday glam",
    },
]

SUMMARY = {
    "must_buy": [
        "01 · When We Met Capri Jumpsuit — Ivory (Blast Fest icon look)",
        "03 · Happy With You Skirt Set — White + Cowboy Boots (show stopper)",
        "07 · Champagne Wishes Lace Micro Mini — Red + Gold Heels (date night elite)",
        "13 · Alessandra Ruched Ruffle Gown — Burgundy (formal queen moment)",
        "15 · 24 Karat Gold Strapless Jacquard Mini (NYE / birthday must-have)",
    ],
    "skip": [
        "Reconsider the mesh jumpsuit (#11) if festival setting lacks changing facilities",
        "Micro mini (#07) requires full confidence — ensure you love the length first",
    ],
    "versatile": [
        "Coastal Crush Crochet Fringe Set (#09) — boat → brunch → dinner",
        "Take A Bow Capri Legging (#05) — style up or down endlessly",
        "Living On Edge Denim Pant Set (#14) — wear as a set or split into separates",
        "Lust Over You Off-White Bodysuit (#08 piece) — pairs with jeans, skirts, everything",
    ],
    "blast_fest_best": "Outfit #03 — Happy With You White Skirt Set + White Cowboy Hat + Brown Studded Cowboy Boots. This is THE moment.",
    "rewear_best": [
        "#05 Take A Bow Capri Legging — pairs with 10+ tops",
        "#14 Living On Edge Denim Set — jacket + pants work as separates",
        "#04 Olive Jeans + Stone Crop Top — mix-and-match friendly",
    ],
}

# ── Slide Builders ────────────────────────────────────────────────────────────

def build_title_slide(prs):
    slide = prs.slides.add_slide(blank_layout(prs))
    fill_bg(slide)

    # Top gold rule
    gold_rule(slide, Inches(0.5), Inches(0.4), Inches(12.33))

    # KENNA'S — large serif display
    add_textbox(slide, "K E N N A ' S",
                Inches(0.5), Inches(0.65), Inches(12.33), Inches(1.2),
                font_name="Georgia", font_size=Pt(72),
                bold=True, color=CREAM, align=PP_ALIGN.CENTER)

    # FASHION NOVA — gold
    add_textbox(slide, "F A S H I O N   N O V A",
                Inches(0.5), Inches(1.75), Inches(12.33), Inches(0.7),
                font_name="Georgia", font_size=Pt(30),
                bold=False, color=GOLD, align=PP_ALIGN.CENTER)

    # LOOKBOOK — very large
    add_textbox(slide, "L O O K B O O K",
                Inches(0.5), Inches(2.3), Inches(12.33), Inches(1.8),
                font_name="Georgia", font_size=Pt(96),
                bold=True, color=CREAM, align=PP_ALIGN.CENTER)

    # Mid gold rule
    gold_rule(slide, Inches(2.5), Inches(4.25), Inches(8.33))

    # Edition line
    add_textbox(slide, "2 0 2 6   E D I T I O N",
                Inches(0.5), Inches(4.4), Inches(12.33), Inches(0.5),
                font_name="Georgia", font_size=Pt(14),
                bold=False, color=TAUPE, align=PP_ALIGN.CENTER)

    # Sections list
    section_text = "  BLAST FEST  ·  BOAT DAY / VACATION  ·  BRUNCH / WINERY  ·  DATE NIGHT  ·  CASUAL REWEAR  "
    add_textbox(slide, section_text,
                Inches(0.5), Inches(5.0), Inches(12.33), Inches(0.5),
                font_name="Georgia", font_size=Pt(10),
                italic=True, color=GOLD_LT, align=PP_ALIGN.CENTER)

    # Bottom gold rule
    gold_rule(slide, Inches(0.5), Inches(6.9), Inches(12.33))

    # Byline
    add_textbox(slide, "Curated for Kenna  ·  15 Outfits",
                Inches(0.5), Inches(7.0), Inches(12.33), Inches(0.35),
                font_name="Georgia", font_size=Pt(9),
                italic=True, color=TAUPE, align=PP_ALIGN.CENTER)


def build_measurements_slide(prs):
    slide = prs.slides.add_slide(blank_layout(prs))
    fill_bg(slide)

    # Left accent panel
    add_rect(slide, Inches(0), Inches(0), Inches(0.18), H, fill_color=GOLD)

    # Title
    gold_rule(slide, Inches(0.5), Inches(0.55), Inches(12.0))
    add_textbox(slide, "YOUR FIT GUIDE  ·  MEASUREMENTS & SIZE NOTES",
                Inches(0.5), Inches(0.65), Inches(12.0), Inches(0.5),
                font_name="Georgia", font_size=Pt(10),
                bold=False, italic=True, color=GOLD, align=PP_ALIGN.CENTER)
    add_textbox(slide, "K E N N A",
                Inches(0.5), Inches(1.1), Inches(12.0), Inches(1.0),
                font_name="Georgia", font_size=Pt(60),
                bold=True, color=CREAM, align=PP_ALIGN.CENTER)
    gold_rule(slide, Inches(0.5), Inches(2.1), Inches(12.0))

    # Measurement boxes — 4 across
    labels = list(MEASUREMENTS.keys())
    values = list(MEASUREMENTS.values())

    box_w = Inches(2.8)
    gap   = Inches(0.35)
    start_x = Inches(0.55)
    start_y = Inches(2.4)
    row2_y  = Inches(4.2)

    row1 = labels[:4]
    row2 = labels[4:]

    for i, (lbl, val) in enumerate(zip(row1, [values[j] for j in range(4)])):
        x = start_x + i * (box_w + gap)
        add_rect(slide, x, start_y, box_w, Inches(1.5), fill_color=PANEL, line_color=GOLD)
        add_textbox(slide, lbl.upper(),
                    x + Inches(0.15), start_y + Inches(0.15), box_w - Inches(0.3), Inches(0.35),
                    font_name="Georgia", font_size=Pt(9), color=GOLD, bold=True)
        add_textbox(slide, val,
                    x + Inches(0.15), start_y + Inches(0.55), box_w - Inches(0.3), Inches(0.75),
                    font_name="Georgia", font_size=Pt(22), color=CREAM, bold=True)

    # Row 2 — remaining 3 items + note box
    row2_items = list(zip(labels[4:], values[4:]))
    for i, (lbl, val) in enumerate(row2_items[:3]):
        x = start_x + i * (box_w + gap)
        add_rect(slide, x, row2_y, box_w, Inches(1.5), fill_color=PANEL, line_color=GOLD)
        add_textbox(slide, lbl.upper(),
                    x + Inches(0.15), row2_y + Inches(0.15), box_w - Inches(0.3), Inches(0.35),
                    font_name="Georgia", font_size=Pt(9), color=GOLD, bold=True)
        add_textbox(slide, val,
                    x + Inches(0.15), row2_y + Inches(0.55), box_w - Inches(0.3), Inches(0.8),
                    font_name="Georgia", font_size=Pt(16), color=CREAM, bold=True)

    # Note box
    note_x = start_x + 3 * (box_w + gap)
    add_rect(slide, note_x, row2_y, box_w, Inches(1.5), fill_color=GOLD, line_color=None)
    add_textbox(slide, "PRO TIP",
                note_x + Inches(0.15), row2_y + Inches(0.1), box_w - Inches(0.3), Inches(0.35),
                font_name="Georgia", font_size=Pt(10), color=BG, bold=True)
    add_textbox(slide, "Always size up in non-stretch denim. Go true to size in stretchy knits.",
                note_x + Inches(0.15), row2_y + Inches(0.45), box_w - Inches(0.3), Inches(0.9),
                font_name="Georgia", font_size=Pt(10), color=BG, italic=True, word_wrap=True)

    gold_rule(slide, Inches(0.5), Inches(6.9), Inches(12.0))


def build_section_divider(prs, section_name, outfit_count):
    slide = prs.slides.add_slide(blank_layout(prs))
    fill_bg(slide)

    # Full-width gold side bar
    add_rect(slide, Inches(0), Inches(0), Inches(0.35), H, fill_color=GOLD)

    # Section number / context
    add_textbox(slide, "S E C T I O N",
                Inches(1.0), Inches(1.8), Inches(11.0), Inches(0.5),
                font_name="Georgia", font_size=Pt(12),
                italic=True, color=GOLD, align=PP_ALIGN.LEFT)

    add_textbox(slide, section_name,
                Inches(1.0), Inches(2.2), Inches(11.0), Inches(2.0),
                font_name="Georgia", font_size=Pt(72),
                bold=True, color=CREAM, align=PP_ALIGN.LEFT)

    gold_rule(slide, Inches(1.0), Inches(4.3), Inches(10.0))

    add_textbox(slide, f"{outfit_count} outfit{'s' if outfit_count > 1 else ''} curated for this occasion",
                Inches(1.0), Inches(4.5), Inches(10.0), Inches(0.5),
                font_name="Georgia", font_size=Pt(13),
                italic=True, color=TAUPE, align=PP_ALIGN.LEFT)

    gold_rule(slide, Inches(1.0), Inches(6.9), Inches(10.0))


def build_outfit_slide(prs, outfit):
    slide = prs.slides.add_slide(blank_layout(prs))
    fill_bg(slide)

    # ── Left column: image placeholder ───────────────────────────────────────
    img_x = Inches(0.35)
    img_y = Inches(0.35)
    img_w = Inches(5.2)
    img_h = Inches(6.7)

    add_rect(slide, img_x, img_y, img_w, img_h,
             fill_color=PANEL, line_color=GOLD, line_width=Pt(1.0))

    # Camera icon visual (stylized text placeholder)
    add_textbox(slide, "[ AI MOCKUP ]",
                img_x + Inches(0.2), img_y + Inches(2.4), img_w - Inches(0.4), Inches(0.5),
                font_name="Georgia", font_size=Pt(13),
                bold=True, color=GOLD, align=PP_ALIGN.CENTER)

    add_textbox(slide,
                "Insert AI mockup of\nKenna in this outfit here.",
                img_x + Inches(0.2), img_y + Inches(3.0), img_w - Inches(0.4), Inches(1.2),
                font_name="Georgia", font_size=Pt(10),
                italic=True, color=TAUPE, align=PP_ALIGN.CENTER)

    # AI Prompt at bottom of image box
    prompt_lines = [
        f"Prompt: Create a realistic fashion mockup of Kenna",
        f"wearing the {outfit['name']} — {outfit['colorway']}.",
        f"Setting: {outfit['prompt_setting']}.",
        f"Hair: {outfit['prompt_hair']}.",
        "Use reference photos for face, skin tone & curves.",
    ]
    prompt_text = "\n".join(prompt_lines)
    add_textbox(slide, prompt_text,
                img_x + Inches(0.15), img_y + Inches(5.4), img_w - Inches(0.3), Inches(1.1),
                font_name="Georgia", font_size=Pt(7),
                italic=True, color=TAUPE, align=PP_ALIGN.LEFT, word_wrap=True)

    # ── Right column: outfit details ──────────────────────────────────────────
    rx  = Inches(5.9)
    rw  = Inches(7.1)
    ry  = Inches(0.35)

    # Section badge
    add_textbox(slide, f"— {outfit['section']} —",
                rx, ry, rw, Inches(0.35),
                font_name="Georgia", font_size=Pt(9),
                italic=True, color=GOLD, align=PP_ALIGN.LEFT)

    # Outfit number
    add_textbox(slide, f"NO. {outfit['number']}",
                rx, ry + Inches(0.3), rw, Inches(0.35),
                font_name="Georgia", font_size=Pt(9),
                color=TAUPE, align=PP_ALIGN.LEFT)

    # Outfit name
    add_textbox(slide, outfit["name"],
                rx, ry + Inches(0.58), rw, Inches(0.85),
                font_name="Georgia", font_size=Pt(22),
                bold=True, color=CREAM, align=PP_ALIGN.LEFT, word_wrap=True)

    # Colorway
    add_textbox(slide, outfit["colorway"].upper(),
                rx, ry + Inches(1.38), rw, Inches(0.3),
                font_name="Georgia", font_size=Pt(10),
                italic=True, color=GOLD_LT, align=PP_ALIGN.LEFT)

    gold_rule(slide, rx, ry + Inches(1.72), rw - Inches(0.5))

    # Detail sections — stacked
    detail_y = ry + Inches(1.85)
    detail_gap = Inches(0.08)

    def detail_block(label, content_lines, y_start):
        add_textbox(slide, label,
                    rx, y_start, rw, Inches(0.28),
                    font_name="Georgia", font_size=Pt(8),
                    bold=True, color=GOLD)
        yd = y_start + Inches(0.24)
        for line in content_lines:
            add_textbox(slide, f"  {line}",
                        rx, yd, rw, Inches(0.28),
                        font_name="Georgia", font_size=Pt(9),
                        color=CREAM, word_wrap=True)
            yd += Inches(0.27)
        return yd + detail_gap

    cur_y = detail_y
    cur_y = detail_block("PIECES INCLUDED", outfit["pieces"], cur_y)
    cur_y = detail_block("SHOES",           [outfit["shoes"]], cur_y)
    cur_y = detail_block("ACCESSORIES",     [outfit["accessories"]], cur_y)
    cur_y = detail_block("OCCASION",        [outfit["occasion"]], cur_y)
    cur_y = detail_block("HAIR + MAKEUP",   [outfit["hair"]], cur_y)
    cur_y = detail_block("SIZE RECOMMENDATION", [outfit["size_rec"]], cur_y)

    gold_rule(slide, rx, cur_y + Inches(0.05), rw - Inches(0.5))
    cur_y += Inches(0.18)

    # Buy / Skip / Alter
    add_textbox(slide, "BUY / SKIP / ALTER",
                rx, cur_y, rw, Inches(0.28),
                font_name="Georgia", font_size=Pt(8),
                bold=True, color=GOLD)
    cur_y += Inches(0.28)

    notes = outfit["notes"]
    for key, label, col in [("buy", "BUY ›", GOLD_LT), ("skip", "SKIP ›", TAUPE), ("alter", "ALTER ›", CREAM)]:
        val = notes.get(key, "—")
        add_textbox(slide, f"  {label}  {val}",
                    rx, cur_y, rw, Inches(0.28),
                    font_name="Georgia", font_size=Pt(9),
                    italic=(key != "buy"), color=col, word_wrap=True)
        cur_y += Inches(0.27)

    # Bottom gold rule
    gold_rule(slide, Inches(0.35), Inches(7.28), Inches(12.63))


def build_summary_slide(prs):
    slide = prs.slides.add_slide(blank_layout(prs))
    fill_bg(slide)

    # Gold side bar
    add_rect(slide, Inches(0), Inches(0), Inches(0.2), H, fill_color=GOLD)

    # Title
    add_textbox(slide, "FINAL EDIT  ·  KENNA'S LOOKBOOK SUMMARY",
                Inches(0.5), Inches(0.3), Inches(12.5), Inches(0.4),
                font_name="Georgia", font_size=Pt(9),
                italic=True, color=GOLD, align=PP_ALIGN.LEFT)
    add_textbox(slide, "The Verdict",
                Inches(0.5), Inches(0.65), Inches(7.0), Inches(0.75),
                font_name="Georgia", font_size=Pt(40),
                bold=True, color=CREAM, align=PP_ALIGN.LEFT)
    gold_rule(slide, Inches(0.5), Inches(1.45), Inches(12.5))

    # Two-column layout
    left_x  = Inches(0.5)
    right_x = Inches(7.0)
    col_w   = Inches(6.1)
    col_y   = Inches(1.6)

    # ── LEFT COLUMN ──
    def sum_block(title, items, x, y, w):
        add_textbox(slide, title,
                    x, y, w, Inches(0.32),
                    font_name="Georgia", font_size=Pt(9),
                    bold=True, color=GOLD)
        cy = y + Inches(0.3)
        for item in items:
            add_textbox(slide, f"  ›  {item}",
                        x, cy, w, Inches(0.32),
                        font_name="Georgia", font_size=Pt(9),
                        color=CREAM, word_wrap=True)
            cy += Inches(0.3)
        return cy + Inches(0.1)

    cy_l = col_y
    cy_l = sum_block("★  TOP 5 MUST-BUY OUTFITS", SUMMARY["must_buy"], left_x, cy_l, col_w)

    gold_rule(slide, left_x, cy_l, col_w - Inches(0.3))
    cy_l += Inches(0.15)
    cy_l = sum_block("✕  ITEMS TO SKIP / RECONSIDER", SUMMARY["skip"], left_x, cy_l, col_w)

    # ── RIGHT COLUMN ──
    cy_r = col_y
    cy_r = sum_block("↺  MOST VERSATILE PIECES", SUMMARY["versatile"], right_x, cy_r, col_w)

    gold_rule(slide, right_x, cy_r, col_w - Inches(0.3))
    cy_r += Inches(0.15)

    add_textbox(slide, "★  BEST BLAST FEST LOOK",
                right_x, cy_r, col_w, Inches(0.32),
                font_name="Georgia", font_size=Pt(9),
                bold=True, color=GOLD)
    cy_r += Inches(0.3)
    add_textbox(slide, f"  ›  {SUMMARY['blast_fest_best']}",
                right_x, cy_r, col_w, Inches(0.6),
                font_name="Georgia", font_size=Pt(9),
                italic=True, color=CREAM, word_wrap=True)
    cy_r += Inches(0.7)

    gold_rule(slide, right_x, cy_r, col_w - Inches(0.3))
    cy_r += Inches(0.15)
    cy_r = sum_block("↺  BEST REWEAR PIECES", SUMMARY["rewear_best"], right_x, cy_r, col_w)

    # Bottom bar
    gold_rule(slide, Inches(0.5), Inches(7.1), Inches(12.5))
    add_textbox(slide,
                "Kenna's Fashion Nova Lookbook  ·  2026 Edition  ·  15 Outfits  ·  5 Occasions",
                Inches(0.5), Inches(7.17), Inches(12.5), Inches(0.28),
                font_name="Georgia", font_size=Pt(8),
                italic=True, color=TAUPE, align=PP_ALIGN.CENTER)


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    prs = new_prs()

    build_title_slide(prs)
    build_measurements_slide(prs)

    # Group outfits by section in order
    section_order = [s[0] for s in SECTIONS]
    grouped = {s: [] for s in section_order}
    for o in OUTFITS:
        grouped[o["section"]].append(o)

    for section_name in section_order:
        outfits = grouped[section_name]
        if not outfits:
            continue
        build_section_divider(prs, section_name, len(outfits))
        for outfit in outfits:
            build_outfit_slide(prs, outfit)

    build_summary_slide(prs)

    out_path = "/home/user/kenna-blast-fest-snatched-tracker/Kennas_Fashion_Nova_Lookbook_2026.pptx"
    prs.save(out_path)
    print(f"Saved → {out_path}")
    print(f"Total slides: {len(prs.slides)}")

if __name__ == "__main__":
    main()
