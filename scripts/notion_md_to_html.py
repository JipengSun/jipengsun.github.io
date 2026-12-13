#!/usr/bin/env python3
"""Convert Notion MCP <content> markdown-ish text to safe HTML fragments."""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

NOTION_TO_SLUG: dict[str, str] = {
    "26b01d9f528780a9914cc854c5c6ff53": "diffraction-grating-formula",
    "31701d9f5287800389c5d2da8aa83874": "robotics",
    "31701d9f52878046a137f3a1df660d09": "world-models",
    "31701d9f5287804d82e1fa6fb1a684f7": "flow-matching",
    "31701d9f5287807c9ee3cc590ab568e1": "math",
    "31701d9f528780bfad6bc104c07c1e1a": "optics",
    "31701d9f5287801988e1eadf0f2946d1": "angular-spectrum-method",
    "31701d9f52878051979ed76c387d319b": "orthographic-images-to-hologram",
    "31701d9f528780deb467c76c3b117c63": "machine-learning",
    "31801d9f52878017a966fe9c0b3fb4dd": "generative-methods-for-deconv",
    "31a01d9f528780459aa0dd0527ab6873": "computational-imaging",
    "31a01d9f52878048ae50fab695d977cb": "pnp-with-diffusion",
    "31a01d9f5287804cb1baea8ce98a4d71": "diffusion-from-sdes",
    "31901d9f5287805babfff04648a24e34": "stokes-vectors",
    "32b01d9f5287801499f9f5a715df87b1": "diffusion-model",
    "32c01d9f52878006a8e4dee9db27dd3d": "ddpms-ddims-amp-score-based",
    "32c01d9f528780238102c422cb28845c": "kl-divergence",
    "32c01d9f5287804792e1da18a5b91188": "elbo",
    "32c01d9f52878062a470f201d04b52b8": "classifier-free-guidance",
    "32c01d9f528780789c4ff2887d8083bf": "ddim",
    "32c01d9f528780c998eeffe7cf6a3ee9": "vae-vs-diffusion-elbo",
    "33001d9f5287801ba5ccd81fa27b4263": "optimization",
    "33001d9f5287806db4bef231ce5d0355": "admm",
    "33301d9f52878014b40ff77d90d4ae7b": "proximal-algorithms",
    "33301d9f52878038a6f0d88e61ba2406": "hqs",
    "33301d9f5287806d911bd48dbf8729cf": "analytical-proximal-operators",
    "33301d9f5287807dbac3cc0b43950e45": "neural-proximal-operators",
    "33301d9f5287808b81ace1893b7a4282": "lagrangian-method",
    "33401d9f52878085af98de3ec4befad3": "lucas-kanade-example",
    "33401d9f528780b6905cfccf8865e1ce": "raft",
    "33401d9f528780b996e0fb59323b447f": "optical-flow",
    "33401d9f528780c695b4db4ec21ea13a": "computer-vision",
    "33601d9f5287804f95a7fed3efafb131": "mean-flow",
    "33901d9f52878061b15ce12ba00b5a33": "improved-mean-flow-imf",
    "33b01d9f52878023ae1fdd9460f81992": "self-attention",
    "33b01d9f5287806f9ce5f06def87d02a": "vision-transformer-vit",
    "33b01d9f528780809920d77feccea568": "classifier-free-guidance-cfg",
    "33b01d9f52878094a2f1d26eeebe0983": "diffusion-transformer-dit",
    "34901d9f5287801981a7e6a7eab9ddc5": "backpropagation",
    "34901d9f528780b8a125f62ee430ac4d": "camera-intrinsic-matrix",
    "34901d9f528780e69a8fe7e6a50c7fa9": "autodiff",
    "34a01d9f5287803f9dd9c7b0fe8b759b": "bundle-adjustment",
    "35501d9f5287801e9a5ce5862e81f512": "nerf",
    "35501d9f528780ab9d0efc6831a5611e": "camera-extrinsic-matrix",
    "35501d9f528780dabe98fe56ccb15d78": "3d-gaussian-splatting",
    "35501d9f528780ddafd2dcb09d9a6cb7": "computer-graphics",
    "35601d9f528780b1bebcdb71d1a4286a": "colmap",
    "38a01d9f5287805b82fdcae26cf31b5d": "hilbert-transform",
    "38801d9f5287800b9a19c373657d5f0f": "graph-fourier-transform",
    "38801d9f528780bba92ae8ec6eb6bbe6": "eigenvalue-decomposition",
    "38b01d9f528780e7aed4f17ee52b1ea8": "neuromorphic-computing",
    "38c01d9f52878005b825ffcbba1dc59e": "leaky-integrate-and-fire-lif",
    "38c01d9f528780cc840bc7b7d7aa47a6": "hebbian-learning",
    "38c01d9f52878028b056fe2c5b7c8b2a": "spike-timing-dependent-plasticity-stdp",
    "38d01d9f52878028b056fe2c5b7c8b2a": "spike-timing-dependent-plasticity-stdp",
    "38d01d9f52878072be3bccd6ec6e4fdd": "surrogate-gradient-learning",
    "39501d9f5287800b9f51c679ab4c2d9e": "neural-tangent-kernel-ntk",
    "39601d9f528780b1a951e74bf5bb4ff6": "nano-optical-polarization-control",
    "3ff01d9f5287818f8f62f8215f27b5b2": "flat-optics",
    "40101d9f52878101ab35fe262d146050": "polarization",
    "40101d9f528781f88727c41cab9ae359": "optical-waveguides",
    "40501d9f528781519eedf6c8979dd90f": "3d-rotations",
    "40501d9f528781ea9889c9e1169e6858": "forward-kinematics",
    "40501d9f52878187ade0e5ca96b148c5": "inverse-kinematics",
    "40501d9f5287817eb5c4dcbb3e7b7cc2": "manipulator-jacobian",
    "40b01d9f5287815ca44cd88a6e0c7215": "discriminative-vs-generative",
    "40d01d9f528781e3983bcdaad476a6a4": "robot-arm-dynamics",
    "40e01d9f5287813b801dd0e32f9845c7": "robot-arm-feedback-control",
    "43301d9f528781ad9625f7fd8a6433c0": "robot-arm-motion-planning",
    "43501d9f528781a3a9b0fe34d5da6a81": "analog-to-digital-converters",
    "40e01d9f52878122985fc2caaf5fccc1": "reinforcement-learning",
    "41201d9f528781ff93a1e7304d12a774": "variational-autoencoder",
    "41401d9f5287816a934afc1a3ccf2ca7": "generative-adversarial-network",
    "41501d9f528781d884fff90dcbe3a49c": "maxwell-equations",
}


def extract_from_mcp_view(raw: str) -> tuple[str, str]:
    title = "Untitled"
    m_prop = re.search(r"<properties>\s*(\{[^<]*\})\s*</properties>", raw, re.DOTALL)
    if m_prop:
        blob = m_prop.group(1).strip()
        try:
            title = json.loads(blob).get("title", title)
        except json.JSONDecodeError:
            m_t = re.search(r'"title"\s*:\s*"((?:[^"\\]|\\.)*)"', blob)
            if m_t:
                title = m_t.group(1).replace(r"\"", '"').replace(r"\\", "\\")
    m_c = re.search(r"<content>\s*([\s\S]*?)\s*</content>", raw)
    body = m_c.group(1).strip() if m_c else ""
    title = re.sub(r"\*\*", "", title).strip()
    return title, body


MENTION_PAGE = re.compile(
    r'<mention-page url="https://(?:www\.notion\.so/|app\.notion\.com/p/)([a-f0-9]{32})"\s*/>',
)


def _title_from_raw(pid: str) -> str | None:
    raw_path = Path(__file__).resolve().parents[1] / "knowledge" / "raw" / f"{pid}.txt"
    if not raw_path.is_file():
        return None
    title, _ = extract_from_mcp_view(raw_path.read_text(encoding="utf-8"))
    return title if title and title != "Untitled" else None


def replace_mentions(md: str) -> str:
    def humanize_slug(slug: str) -> str:
        return " ".join(slug.replace("-", " ").split()).title()

    def repl(m: re.Match[str]) -> str:
        pid = m.group(1)
        slug = NOTION_TO_SLUG.get(pid)
        if not slug:
            return m.group(0)
        label = _title_from_raw(pid) or humanize_slug(slug)
        return f"[{label}]({slug}.html)"

    return MENTION_PAGE.sub(repl, md)


INLINE_TOK = re.compile(
    r"(\$`[^`]+`\$|\*\*.+?\*\*|`.+?`|\[[^\]]*\]\([^)]*\))"
)

INLINE_MATH_ONLY = re.compile(r"^\$`([^`]+)`\$")
DISPLAY_MATH_ONLY = re.compile(r"^\$\$([\s\S]+?)\$\$$")
ESCAPED_DISPLAY_MATH = re.compile(r"^\\\$\\\$((?:[^\\]|\\.)+?)\\\$\\\$$")
ESCAPED_INLINE_MATH = re.compile(r"^\\\$((?:[^\\]|\\.)+?)\\\$$")
KATEX_INLINE_LINE = re.compile(r"^\\\(([\s\S]+?)\\\)$")
KATEX_DISPLAY_LINE = re.compile(r"^\\\[([\s\S]+?)\\\]$")


def unescape_notion_braces(tex: str) -> str:
    """Unescape Notion brace/underscore markers without touching LaTeX backslashes."""
    tex = tex.replace(r"\{", "{").replace(r"\}", "}")
    tex = tex.replace(r"\^", "^").replace(r"\_", "_")
    return tex.strip()


def unescape_notion_latex(tex: str, *, from_escaped_dollar: bool = False) -> str:
    """Convert Notion-escaped LaTeX to KaTeX-ready form."""
    tex = unescape_notion_braces(tex)
    if from_escaped_dollar:
        while "\\\\" in tex:
            tex = tex.replace("\\\\", "\\")
    return tex


def normalize_tex(tex: str, *, from_escaped_dollar: bool = False) -> str:
    return unescape_notion_latex(tex, from_escaped_dollar=from_escaped_dollar)


def inline_math(tex: str, *, from_escaped_dollar: bool = False) -> str:
    """KaTeX inline delimiter without HTML wrapper (auto-render friendly)."""
    return r"\(" + normalize_tex(tex, from_escaped_dollar=from_escaped_dollar) + r"\)"


def display_math(tex: str, *, from_escaped_dollar: bool = False) -> str:
    """KaTeX display delimiter (single line for auto-render)."""
    tex = normalize_tex(tex, from_escaped_dollar=from_escaped_dollar)
    tex = re.sub(r"\s*\n\s*", " ", tex.strip())
    return r"\[" + tex + r"\]"


def is_standalone_math_line(line: str) -> str | None:
    st = line.strip()
    for pat in (
        INLINE_MATH_ONLY,
        DISPLAY_MATH_ONLY,
        ESCAPED_DISPLAY_MATH,
        ESCAPED_INLINE_MATH,
        KATEX_DISPLAY_LINE,
        KATEX_INLINE_LINE,
    ):
        m = pat.match(st)
        if m:
            escaped = pat in (ESCAPED_DISPLAY_MATH, ESCAPED_INLINE_MATH)
            return normalize_tex(m.group(1), from_escaped_dollar=escaped)
    return None


PLAIN_ESCAPE = re.compile(r"\\([\[\]{}_*#|~])")


def unescape_plain(text: str) -> str:
    """Notion escapes markdown punctuation in plain text (\\{s\\}, SERIES\\_LINE); drop the backslashes."""
    return PLAIN_ESCAPE.sub(r"\1", text)


def inline_format_text(text: str) -> str:
    """Inline **bold**, `code`, [text](url), $`tex`$ → HTML (math passed through for KaTeX)."""
    result: list[str] = []
    pos = 0
    for m in INLINE_TOK.finditer(text):
        if m.start() > pos:
            plain = text[pos : m.start()]
            plain = unescape_plain(plain)
            result.append(html.escape(plain, quote=False))
        tok = m.group(1)
        if tok.startswith("$`") and tok.endswith("`$"):
            tex = tok[2:-2].strip()
            result.append(inline_math(tex))
        elif tok.startswith("**") and tok.endswith("**"):
            inner = unescape_plain(tok[2:-2])
            result.append("<strong>" + html.escape(inner, quote=False) + "</strong>")
        elif tok.startswith("`") and tok.endswith("`"):
            result.append("<code>" + html.escape(tok[1:-1], quote=False) + "</code>")
        elif tok.startswith("["):
            m2 = re.match(r"\[([^\]]*)\]\(([^)]*)\)", tok)
            if m2:
                lab, href = m2.group(1), m2.group(2)
                lab_html = inline_format_text(lab) if lab else ""
                eh = html.escape(href, quote=True)
                if href.startswith("http://") or href.startswith("https://"):
                    result.append(
                        f'<a href="{eh}" target="_blank" rel="noopener">{lab_html}</a>'
                    )
                else:
                    result.append(f'<a href="{eh}">{lab_html}</a>')
            else:
                result.append(html.escape(tok, quote=False))
        else:
            result.append(html.escape(tok, quote=False))
        pos = m.end()
    if pos < len(text):
        tail = unescape_plain(text[pos:])
        result.append(html.escape(tail, quote=False))
    return "".join(result)


IMG_LINE = re.compile(r"^!\[([^\]]*)\]\(([^)]+)\)$")  # ![caption](src); Notion exports leave the caption empty
COLUMN_TAG = re.compile(r"^</?columns?>$")
LINK_ONLY = re.compile(r"^\[[^\]]*\]\(([^)]+\.html)\)$")


def parse_link_only(line: str) -> tuple[str, str] | None:
    m = LINK_ONLY.match(line.strip())
    if not m:
        return None
    m2 = re.match(r"^\[([^\]]*)\]\(([^)]+\.html)\)$", line.strip())
    if not m2:
        return None
    return m2.group(1), m2.group(2)


def render_link_list(items: list[tuple[str, str]]) -> str:
    lis = []
    for lab, href in items:
        eh = html.escape(href, quote=True)
        lab_html = inline_format_text(lab)
        lis.append(f'<li><a href="{eh}">{lab_html}</a></li>')
    return '<ul class="kn-link-list">' + "".join(lis) + "</ul>"


NOTION_BACKTICK_MATH = re.compile(r"\$`([\s\S]*?)`\$")


def replace_notion_math(md: str) -> str:
    """Notion exports math as $`...`$ (possibly multiline), \\$...\\$, or \\$\\$...\\$\\$."""

    def notion_bt(m: re.Match[str]) -> str:
        tex = m.group(1)
        if "\n" in tex or "\\begin" in tex:
            return display_math(tex)
        return inline_math(tex)

    def disp(m: re.Match[str]) -> str:
        return display_math(m.group(1), from_escaped_dollar=True)

    def inl(m: re.Match[str]) -> str:
        return inline_math(m.group(1), from_escaped_dollar=True)

    def block(m: re.Match[str]) -> str:
        return "\n" + display_math(" ".join(line.strip() for line in m.group(1).splitlines())) + "\n"

    # Notion equation blocks export as a "$$" line, the TeX, and a closing "$$" line.
    md = re.sub(r"^\$\$[ \t]*\n([\s\S]*?)\n[ \t]*\$\$[ \t]*$", block, md, flags=re.M)
    md = NOTION_BACKTICK_MATH.sub(notion_bt, md)
    md = re.sub(r"\\\$\\\$((?:[^\\]|\\.)+?)\\\$\\\$", disp, md, flags=re.S)
    md = re.sub(r"\\\$((?:[^\\]|\\.)+?)\\\$", inl, md)
    return md


def figure_alt(heading: str, title: str) -> str:
    """Describe where a figure sits, since Notion gives us no alt text to carry over."""

    def clean(text: str) -> str:
        text = re.sub(r"<[^>]+>", "", text)
        text = re.sub(r"[*`#]", "", text)
        text = re.sub(r"\\[\(\)\[\]]", "", text)
        return re.sub(r"\s+", " ", text).strip(" :–—-")

    heading, title = clean(heading), clean(title)
    if heading and title:
        return f"Figure from “{heading}” in {title}"
    if heading:
        return f"Figure from “{heading}”"
    if title:
        return f"Figure from {title}"
    return "Figure"


def notion_body_to_html(md: str, title: str = "") -> str:
    md = replace_mentions(md)
    md = replace_notion_math(md)
    md = re.sub(r"<empty-block/>", "\n\n", md)
    md = md.replace("\r\n", "\n")

    blocks: list[str] = []
    lines = md.split("\n")
    n = len(lines)
    i = 0

    def flush_para(buf: list[str]) -> None:
        if not buf:
            return

        stripped = [line.strip() for line in buf if line.strip()]
        if stripped and all(parse_link_only(line) for line in stripped):
            blocks.append(render_link_list([parse_link_only(line) for line in stripped]))  # type: ignore[misc]
            return

        def flush_shorts(shorts: list[str]) -> None:
            if not shorts:
                return
            if len(shorts) == 1:
                blocks.append("<p>" + inline_format_text(shorts[0]) + "</p>")
            else:
                for s in shorts:
                    blocks.append("<p>" + inline_format_text(s) + "</p>")

        shorts: list[str] = []
        for line in buf:
            st = line.strip()
            if not st:
                continue
            if len(st) > 220:
                flush_shorts(shorts)
                shorts = []
                if "$$" in st:
                    segs = re.split(r"(\$\$[\s\S]*?\$\$)", st)
                    for seg in segs:
                        if seg.startswith("$$") and seg.endswith("$$"):
                            tex = seg[2:-2].strip()
                            blocks.append(f'<p class="kn-math-display">{display_math(tex)}</p>')
                        elif seg.strip():
                            blocks.append("<p>" + inline_format_text(seg.strip()) + "</p>")
                else:
                    blocks.append("<p>" + inline_format_text(st) + "</p>")
            else:
                shorts.append(st)
        flush_shorts(shorts)

    buf: list[str] = []
    # Notion exports images as bare ![](url) with no alt text, so the best available
    # description is where the figure sits: the section it follows, plus the article.
    last_heading = ""
    row_start: int | None = None
    while i < n:
        line = lines[i]
        st = line.strip()
        if not st:
            flush_para(buf)
            buf = []
            i += 1
            continue
        if st == "---":
            flush_para(buf)
            buf = []
            blocks.append("<hr />")
            i += 1
            continue
        math_tex = is_standalone_math_line(st)
        if math_tex is not None:
            flush_para(buf)
            buf = []
            blocks.append(f'<p class="kn-math-display">{display_math(math_tex)}</p>')
            i += 1
            continue
        mcol = COLUMN_TAG.match(st)
        if mcol:
            # Notion columns: the figures between <columns> and </columns> sit side by side
            flush_para(buf)
            buf = []
            if st == "<columns>":
                row_start = len(blocks)
            elif st == "</columns>" and row_start is not None:
                blocks[row_start:] = ['<div class="kn-figure-row">' + "".join(blocks[row_start:]) + "</div>"]
                row_start = None
            i += 1
            continue
        mimg = IMG_LINE.match(st)
        if mimg:
            flush_para(buf)
            buf = []
            caption, src = mimg.group(1).strip(), html.escape(mimg.group(2).strip(), quote=True)
            plain = re.sub(r"\$`([^`]+)`\$", r"\1", caption)
            alt = html.escape(plain or figure_alt(last_heading, title), quote=True)
            figcaption = f"<figcaption>{inline_format_text(caption)}</figcaption>" if caption else ""
            blocks.append(
                f'<figure class="kn-figure"><img src="{src}" alt="{alt}" loading="lazy" />{figcaption}</figure>'
            )
            i += 1
            continue
        mh = re.match(r"(#{1,6})\s+(.*)$", st)
        if mh:
            flush_para(buf)
            buf = []
            # The page <h1> is the article title, so in-body headings start at <h2>.
            lv = min(max(len(mh.group(1)), 2), 6)
            tag = f"h{lv}"
            last_heading = mh.group(2).strip()
            blocks.append(f"<{tag}>{inline_format_text(last_heading)}</{tag}>")
            i += 1
            continue
        link_item = parse_link_only(st)
        if link_item:
            flush_para(buf)
            buf = []
            link_items: list[tuple[str, str]] = [link_item]
            i += 1
            while i < n:
                nxt = parse_link_only(lines[i].strip())
                if not nxt:
                    break
                link_items.append(nxt)
                i += 1
            blocks.append(render_link_list(link_items))
            continue
        if st.startswith("- "):
            flush_para(buf)
            buf = []
            items: list[str] = []
            while i < n and lines[i].strip().startswith("- "):
                item = lines[i].strip()[2:].strip()
                items.append(f"<li>{inline_format_text(item)}</li>")
                i += 1
            blocks.append("<ul>" + "".join(items) + "</ul>")
            continue
        if re.match(r"^\d+\.\s+", st):
            flush_para(buf)
            buf = []
            items = []
            while i < n and re.match(r"^\s*\d+\.\s+", lines[i]):
                item = re.sub(r"^\s*\d+\.\s+", "", lines[i].strip())
                items.append(f"<li>{inline_format_text(item)}</li>")
                i += 1
            blocks.append("<ol>" + "".join(items) + "</ol>")
            continue
        buf.append(st)
        i += 1
    flush_para(buf)
    return "\n".join(blocks)


# The homepage sidebar's icon row (with the YouTube channel), shown under every article.
SITE_FOOTER = """\t\t\t<section id="footer">
\t\t\t\t<ul class="icons">
\t\t\t\t\t<li><a href="https://github.com/JipengSun" class="icon brands fa-github"><span class="label">Github</span></a></li>
\t\t\t\t\t<li><a href="https://www.linkedin.com/in/jipeng-sun-2400bb115/" class="icon brands fa-linkedin"><span class="label">Linkedin</span></a></li>
\t\t\t\t\t<li><a href="https://www.youtube.com/@JPSun-science" class="icon brands fa-youtube" rel="me" data-ga-event="youtube"><span class="label">YouTube</span></a></li>
\t\t\t\t\t<li><a href="https://scholar.google.com/citations?user=eKkSQiEAAAAJ&amp;hl=en" class="icon" data-ga-event="google_scholar"><svg aria-hidden="true" class="svg-inline--fa fa-graduation-cap fa-fw" data-icon="graduation-cap" data-prefix="fas" focusable="false" role="img" viewBox="0 0 640 512"><path fill="currentColor" d="M320 32c-8.1 0-16.1 1.4-23.7 4.1L15.8 137.4C6.3 140.9 0 149.9 0 160s6.3 19.1 15.8 22.6l57.9 20.9C57.3 229.3 48 259.8 48 291.9v28.1c0 28.4-10.8 57.7-22.3 80.8c-6.5 13-13.9 25.8-22.5 37.6C0 442.7-.9 448.3.9 453.4s6 8.9 11.2 10.2l64 16c4.2 1.1 8.7.3 12.4-2s6.3-6.1 7.1-10.4c8.6-42.8 4.3-81.2-2.1-108.7C90.3 344.3 86 329.8 80 316.5V291.9c0-30.2 10.2-58.7 27.9-81.5c12.9-15.5 29.6-28 49.2-35.7l157-61.7c8.2-3.2 17.5.8 20.7 9s-.8 17.5-9 20.7l-157 61.7c-12.4 4.9-23.3 12.4-32.2 21.6l159.6 57.6c7.6 2.7 15.6 4.1 23.7 4.1s16.1-1.4 23.7-4.1L624.2 182.6c9.5-3.4 15.8-12.5 15.8-22.6s-6.3-19.1-15.8-22.6L343.7 36.1C336.1 33.4 328.1 32 320 32zM128 408c0 35.3 86 72 192 72s192-36.7 192-72L496.7 262.6 354.5 314c-11.1 4-22.8 6-34.5 6s-23.5-2-34.5-6L143.3 262.6 128 408z"></path></svg><span class="label">Google Scholar</span></a></li>
\t\t\t\t\t<li><a href="mailto:jipeng.sun@princeton.edu" class="icon solid fa-envelope"><span class="label">Email</span></a></li>
\t\t\t\t</ul>
\t\t\t\t<p class="copyright">&copy; JIPENG SUN <a href="https://jipengsun.github.io/">jipengsun.github.io</a>.</p>
\t\t\t</section>"""


def build_full_page(title: str, inner_html: str, slug: str) -> str:
    nav_back = "../../knowledge-share.html"
    return f"""<!DOCTYPE HTML>
<html lang="en">
<head>
\t<meta charset="utf-8" />
\t<meta name="viewport" content="width=device-width, initial-scale=1, user-scalable=no" />
\t<title>{html.escape(title)} — Knowledge Share — Jipeng Sun</title>
\t<link rel="stylesheet" href="../../assets/css/main.css" />
\t<link rel="stylesheet" href="../../assets/css/knowledge-article.css" />
\t<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.css" crossorigin="anonymous" />
\t<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.js" crossorigin="anonymous"></script>
\t<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/contrib/auto-render.min.js" crossorigin="anonymous" onload="(function(){{var b=document.querySelector('.kn-body');if(!b)return;b.querySelectorAll('span').forEach(function(s){{if(s.children.length)return;var t=s.textContent.trim();if(/^\\\\\\([\\s\\S]*\\\\\\)$/.test(t)||/^\\\\\\[[\\s\\S]*\\\\\\]$/.test(t))s.replaceWith(document.createTextNode(t));}});renderMathInElement(b,{{delimiters:[{{left:'$$',right:'$$',display:true}},{{left:'\\\\(',right:'\\\\)',display:false}},{{left:'\\\\[',right:'\\\\]',display:true}}],throwOnError:false,ignoredTags:['script','noscript','style','textarea','pre','code']}});}})();"></script>
\t<script async src="https://www.googletagmanager.com/gtag/js?id=G-LCC4R0HD24"></script>
\t<script>
\t  window.dataLayer = window.dataLayer || [];
\t  function gtag(){{dataLayer.push(arguments);}}
\t  gtag('js', new Date());
\t  gtag('config', 'G-LCC4R0HD24');
\t</script>
\t<script src="../../assets/js/ga-events.js"></script>
</head>
<body class="is-preload kn-page">
\t<div id="wrapper">
\t\t<header id="header">
\t\t\t<p class="site-title"><a href="../../index.html">Jipeng Sun</a></p>
\t\t\t<nav class="links">
\t\t\t\t<ul>
\t\t\t\t\t<li><a href="../../index.html">Home</a></li>
\t\t\t\t\t<li><a href="../../research.html">Research</a></li>
\t\t\t\t\t<li class="active"><a href="{nav_back}">Knowledge Share</a></li>
\t\t\t\t\t<li><a href="https://sites.northwestern.edu/cs396vrsystems/" data-ga-event="vr_ar_course">VR/AR Course</a></li>
\t\t\t\t</ul>
\t\t\t</nav>
\t\t\t<nav class="main">
\t\t\t\t<ul>
\t\t\t\t\t<li class="search"><a class="fa-search" href="#search">Search</a><form id="search" method="get" action="#"><input type="text" name="query" placeholder="Search" /></form></li>
\t\t\t\t\t<li class="menu"><a class="fa-bars" href="#menu">Menu</a></li>
\t\t\t\t</ul>
\t\t\t</nav>
\t\t</header>
\t\t<section id="menu">
\t\t\t<section><form class="search" method="get" action="#"><input type="text" name="query" placeholder="Search" /></form></section>
\t\t\t<section>
\t\t\t\t<ul class="links">
\t\t\t\t\t<li><a href="../../index.html"><h3>Home</h3><p>Jipeng Sun's Homepage</p></a></li>
\t\t\t\t\t<li><a href="../../research.html"><h3>Research</h3><p>Publications &amp; Papers</p></a></li>
\t\t\t\t\t<li><a href="{nav_back}"><h3>Knowledge Share</h3><p>Study notes</p></a></li>
\t\t\t\t\t<li><a href="https://sites.northwestern.edu/cs396vrsystems/" data-ga-event="vr_ar_course"><h3>Teaching</h3><p>VR Summer Course</p></a></li>
\t\t\t\t</ul>
\t\t\t</section>
\t\t</section>
\t\t<div id="main">
\t\t\t<article class="post">
\t\t\t\t<header><div class="title"><h1>{html.escape(title)}</h1></div></header>
\t\t\t\t<p class="kn-back"><a href="{nav_back}">&larr; Back to Knowledge Share</a></p>
\t\t\t\t<div class="kn-body">
{inner_html}
\t\t\t\t</div>
\t\t\t</article>
{SITE_FOOTER}
\t\t</div>
\t</div>
\t<script src="../../assets/js/jquery.min.js"></script>
\t<script src="../../assets/js/browser.min.js"></script>
\t<script src="../../assets/js/breakpoints.min.js"></script>
\t<script src="../../assets/js/util.js"></script>
\t<script src="../../assets/js/main.js"></script>
</body>
</html>
"""


def main() -> None:
    import argparse

    p = argparse.ArgumentParser()
    p.add_argument("mcp_text_file", type=Path, help="File containing raw notion-fetch text field")
    p.add_argument("out_html", type=Path)
    args = p.parse_args()
    raw = args.mcp_text_file.read_text(encoding="utf-8")
    title, body = extract_from_mcp_view(raw)
    # slug from filename stem convention: slug.html's stem
    slug = args.out_html.stem
    inner = notion_body_to_html(body, title)
    args.out_html.parent.mkdir(parents=True, exist_ok=True)
    args.out_html.write_text(build_full_page(title, "\t\t\t\t" + inner.replace("\n", "\n\t\t\t\t"), slug), encoding="utf-8")


if __name__ == "__main__":
    main()
