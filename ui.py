import html

import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:wght@600;700&display=swap');
:root { --paper:#FBF5E9; --card:#FFFDF8; --ink:#2B2118; --muted:#6B5B4B; --line:#E6D9C3;
        --chai:#C2412D; --brown:#8A5A35; --ochre:#B7791F; --teal:#2F6F73; }
#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] { visibility: hidden; height: 0; }
header[data-testid="stHeader"] { background: transparent; }
.stApp { background: var(--paper); color: var(--ink); }
.block-container { max-width: 1040px; padding-top: 2rem; }
.masthead { padding: .3rem 0 1.5rem; border-bottom: 2px solid var(--ink); margin-bottom: 1.5rem; }
.masthead .brand { font-family: 'Fraunces', Georgia, serif; font-size: 1.05rem; font-weight: 700;
        letter-spacing: .2em; text-transform: uppercase; color: var(--chai); }
.masthead .headline { font-family: 'Fraunces', Georgia, serif; font-size: 2.9rem; font-weight: 700;
        line-height: 1.08; margin: .5rem 0 .7rem; color: var(--ink); max-width: 22ch; }
.masthead .lead { font-size: 1.1rem; color: var(--muted); max-width: 62ch; margin: 0; }
h3 { font-family: 'Fraunces', Georgia, serif; color: var(--ink); font-weight: 700;
        border-bottom: 1px solid var(--line); padding-bottom: .35rem; }
button[data-baseweb="tab"] { font-weight: 600; color: var(--muted); }
button[data-baseweb="tab"][aria-selected="true"] { color: var(--chai); }
div[data-baseweb="tab-highlight"] { background-color: var(--chai); }
div.stButton > button, div.stDownloadButton > button { background: var(--ink); border: 0;
        border-radius: 8px; padding: .55rem 1.5rem; font-weight: 600; }
div.stButton > button p, div.stDownloadButton > button p { color: var(--paper); }
div.stButton > button:hover, div.stDownloadButton > button:hover { background: var(--chai); }
.stTextInput input { border-radius: 8px; background: var(--card); }
[data-baseweb="select"] > div { border-radius: 8px; background: var(--card); }
[data-testid="stExpander"] { border: 1px solid var(--line); border-radius: 10px; background: var(--card); }
[data-testid="stAlert"] { background: #F6EBD3; border-left: 4px solid var(--ochre); border-radius: 8px; color: var(--ink); }
a { color: var(--chai); }
.stamp { display: inline-block; font-family: 'Fraunces', Georgia, serif; font-weight: 700;
        letter-spacing: .08em; text-transform: uppercase; padding: .45rem 1rem; border: 3px solid;
        border-radius: 6px; margin: .3rem 0 .8rem; }
.stamp.same { color: var(--chai); border-color: var(--chai); }
.stamp.similar { color: var(--ochre); border-color: var(--ochre); }
.stamp.none { color: var(--teal); border-color: var(--teal); }
.note { color: var(--muted); margin: .1rem 0 .6rem; }
blockquote.evidence { margin: .2rem 0 1.2rem; padding: .8rem 1rem; background: var(--card);
        border-left: 4px solid var(--brown); font-family: Georgia, serif; font-style: italic; }
blockquote.evidence cite { display: block; margin-top: .4rem; font-style: normal; font-size: .85rem; color: var(--muted); }
.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 14px; margin: .5rem 0 1.2rem; }
.card { display: flex; gap: .8rem; background: var(--card); border: 1px solid var(--line);
        border-radius: 10px; padding: .9rem 1rem; }
.card .num { font-family: 'Fraunces', Georgia, serif; font-size: 1.5rem; font-weight: 700; color: var(--chai); min-width: 1.6rem; }
.card .prod { font-size: .75rem; letter-spacing: .08em; text-transform: uppercase; color: var(--brown); font-weight: 700; }
.card .gap { font-weight: 600; margin: .15rem 0 .4rem; color: var(--ink); }
.card blockquote { margin: 0 0 .5rem; padding-left: .7rem; border-left: 3px solid var(--line);
        font-family: Georgia, serif; font-style: italic; color: var(--muted); font-size: .92rem; }
.card a { font-size: .85rem; font-weight: 600; }
.angle { background: var(--ink); border-radius: 12px; padding: 1.3rem 1.5rem; margin: .5rem 0 1rem; }
.angle .label { font-size: .75rem; letter-spacing: .14em; text-transform: uppercase; color: #E9B872; }
.angle .atitle { font-family: 'Fraunces', Georgia, serif; font-size: 1.6rem; font-weight: 700; margin: .3rem 0 .5rem; color: var(--paper); }
.angle p { color: #EADFCB; margin: 0 0 .8rem; }
.angle .fixes { font-size: .85rem; color: #E9B872; }
.angle .tag { display: inline-block; border: 1px solid #E9B872; padding: 0 .45rem; border-radius: 4px; margin-left: .35rem; color: var(--paper); }
.people { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 12px; margin: .6rem 0 1.2rem; }
.person { background: var(--card); border: 1px solid var(--line); border-radius: 10px; padding: .8rem 1rem; }
.person.moved { border-left: 4px solid #2e9e5b; }
.pname { font-weight: 700; color: var(--ink); }
.pgroup { font-size: .72rem; letter-spacing: .08em; text-transform: uppercase; color: var(--brown); margin-left: .5rem; }
.pline { font-size: .9rem; color: var(--ink); margin: .35rem 0; }
.dot { display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: .45rem; }
.pbasis { font-size: .8rem; color: var(--muted); border-top: 1px solid var(--line); padding-top: .4rem; margin-top: .4rem; }
iframe { border: 1px solid var(--line); border-radius: 12px; }
</style>
"""

HERO = (
    '<div class="masthead"><div class="brand">Simulacra</div>'
    '<div class="headline">Before you build it, see who already did.</div>'
    '<p class="lead">Finds what already exists, quotes what users actually complain about, '
    "and shows how a town of people might react to a better version.</p></div>"
)


def esc(text):
    return html.escape(" ".join(str(text).split())).replace("$", "&#36;")


def apply():
    st.markdown(CSS, unsafe_allow_html=True)


def hero():
    st.markdown(HERO, unsafe_allow_html=True)


def badge(status, text):
    return f'<span class="stamp {status}">{esc(text)}</span>'


def verdict(v, label):
    status = v["status"]
    out = f'<div class="stamp {status}">{esc(label)}</div>'
    if status == "none":
        out += '<p class="note">No close match was found in the pages searched. This does not prove the idea is new.</p>'
        if v.get("reason") == "quote_rejected":
            out += '<p class="note">A possible match was found, but its quote could not be verified, so it is not shown.</p>'
    else:
        out += (
            f'<blockquote class="evidence">\u201c{esc(v["quote"])}\u201d'
            f'<cite>{esc(v["product"])} \u00b7 <a href="{esc(v["url"])}" target="_blank" rel="noopener">source</a></cite>'
            "</blockquote>"
        )
    return out


def complaints(gaps):
    cards = "".join(
        f'<div class="card"><div class="num">{i}</div><div>'
        f'<div class="prod">{esc(g["product"])}</div>'
        f'<div class="gap">{esc(g["gap"])}</div>'
        f'<blockquote>\u201c{esc(g["quote"])}\u201d</blockquote>'
        f'<a href="{esc(g["url"])}" target="_blank" rel="noopener">Source \u2197</a></div></div>'
        for i, g in enumerate(gaps, 1)
    )
    return f'<div class="grid">{cards}</div>'


def angle_card(angle):
    tags = "".join(f'<span class="tag">#{n}</span>' for n in angle["fixes"])
    return (
        '<div class="angle"><div class="label">Suggested angle</div>'
        f'<div class="atitle">{esc(angle["title"])}</div>'
        f'<p>{esc(angle["idea"])}</p>'
        f'<div class="fixes">Fixes complaints {tags}</div></div>'
    )

def people_cards(people, gaps):
    dots = {"support": "#2e9e5b", "oppose": "#d64545", "undecided": "#e0b020"}
    words = {"support": "supports", "oppose": "opposes", "undecided": "undecided"}
    cards = []
    for p in people:
        moved = " moved" if p["before"] != p["after"] else ""
        basis = "; ".join(
            f'#{c}: {esc(gaps[c - 1]["gap"])}' for c in p["cites"] if 1 <= c <= len(gaps)
        )
        cards.append(
            f'<div class="person{moved}">'
            f'<div class="pname">{esc(p["name"])}<span class="pgroup">{esc(p["group"])}</span></div>'
            f'<div class="pline"><i class="dot" style="background:{dots[p["before"]]}"></i>'
            f'Before, {words[p["before"]]}: {esc(p["before_reason"])}</div>'
            f'<div class="pline"><i class="dot" style="background:{dots[p["after"]]}"></i>'
            f'After, {words[p["after"]]}: {esc(p["after_reason"])}</div>'
            + (f'<div class="pbasis">Based on {basis}</div>' if basis else "")
            + "</div>"
        )
    return '<div class="people">' + "".join(cards) + "</div>"
