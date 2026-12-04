import glob
import html
import json
import os
import sys
import time

import streamlit as st

import ui

sys.path.insert(0, "backend")
for key in ("TAVILY_API_KEY", "GROQ_API_KEY", "OLOSTEP_API_KEY", "GROQ_MODEL"):
    try:
        if key in st.secrets:
            os.environ[key] = st.secrets[key]
    except Exception:
        pass

LABELS = {"same": "EXISTS", "similar": "SIMILAR IDEA EXISTS", "none": "NO CLOSE MATCH FOUND IN THE PAGES SEARCHED"}
DAILY_RUNS = 3
COUNTRIES = ["India", "United States", "United Kingdom", "Canada", "Australia",
             "Singapore", "United Arab Emirates", "Anywhere"]
STATES = [
    "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh", "Goa",
    "Gujarat", "Haryana", "Himachal Pradesh", "Jharkhand", "Karnataka", "Kerala",
    "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya", "Mizoram", "Nagaland",
    "Odisha", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura",
    "Uttar Pradesh", "Uttarakhand", "West Bengal",
    "Andaman and Nicobar Islands", "Chandigarh",
    "Dadra and Nagar Haveli and Daman and Diu", "Delhi", "Jammu and Kashmir",
    "Ladakh", "Lakshadweep", "Puducherry",
]
BLOCKED = ["make a bomb", "build a bomb", "write ransomware", "build malware",
           "phishing page", "hack into", "counterfeit money", "stalk someone"]


def safe(text):
    return str(text).replace("$", "\\$")


@st.cache_resource
def store():
    return {"day": "", "runs": 0, "results": {}}


def runs_left():
    s = store()
    today = time.strftime("%Y-%m-%d")
    if s["day"] != today:
        s["day"], s["runs"] = today, 0
    return DAILY_RUNS - s["runs"]


def problem_with(idea):
    if len(idea.split()) < 3:
        return "Please describe the idea in at least 3 words."
    if len(idea) > 300:
        return "Please keep the idea under 300 characters."
    if any(b in idea.lower() for b in BLOCKED):
        return "This tool does not check ideas meant to cause harm."
    return None


def page_for(run):
    template = open("backend/map_template.html", encoding="utf-8").read()
    people = json.dumps(run["people"]).replace("</", "<\\/")
    gaps = json.dumps([{"gap": g["gap"], "product": g["product"]} for g in run["gaps"]]).replace("</", "<\\/")
    title = html.escape(run["angle"]["title"])
    return template.replace("__GAPS__", gaps).replace("__PEOPLE__", people).replace("__TITLE__", title)


_views = [0]


def view_choice():
    _views[0] += 1
    return st.radio("Town view", ["2D", "3D (beta)"], horizontal=True, key=f"town-view-{_views[0]}")


def page_for_3d(run):
    template = open("backend/map3d_template.html", encoding="utf-8").read()
    esc = lambda s: s.replace("</", "<" + chr(92) + "/")
    people = esc(json.dumps(run["people"]))
    gaps = esc(json.dumps([{"gap": g["gap"], "product": g["product"]} for g in run["gaps"]]))
    title = html.escape(run["angle"]["title"])
    return template.replace("__GAPS__", gaps).replace("__PEOPLE__", people).replace("__TITLE__", title)


def show(run, where):
    v = run["verdict"]
    st.markdown(ui.badge(v["status"], LABELS[v["status"]]), unsafe_allow_html=True)
    if v["status"] == "none":
        st.write("No close match found. This does not prove the idea is new.")
        if v.get("reason") == "quote_rejected":
            st.caption("A possible match was found, but its quote could not be verified, so it is not shown.")
    else:
        st.write(safe(f'{v["product"]}: "{v["quote"]}"'))
        st.write(v["url"])
    st.subheader("Verified complaints")
    for i, g in enumerate(run["gaps"], 1):
        st.markdown(safe(f'{i}. **{g["product"]}**: {g["gap"]}  \n"{g["quote"]}" ([source]({g["url"]}))'))
    angle = run["angle"]
    if angle is None:
        st.warning("No verified complaints were found for this idea and place. Try a broader place or a more common idea." if not run["gaps"] else f'Only {len(run["gaps"])} verified complaints were found, which was not enough to suggest an angle.')
        st.subheader("How people might react")
        st.info("Reactions are built from verified complaints and a suggested angle. "
                "Without them, the app does not make reactions up.")
        return
    st.subheader("Suggested angle")
    st.write(safe(f'**{angle["title"]}**: {angle["idea"]}'))
    st.write("Fixes complaints:", ", ".join(str(n) for n in angle["fixes"]))
    st.subheader("How people might react")
    moved = sum(p["before"] != p["after"] for p in run["people"])
    st.write(f'The angle fixes complaints {", ".join(str(n) for n in angle["fixes"])}. '
             f'{moved} of {len(run["people"])} simulated people changed their mind.')
    if view_choice() == "3D (beta)":
        st.iframe(page_for_3d(run), height=830)
        st.caption("The 3D view needs an internet connection. If it does not load, switch back to 2D.")
    else:
        st.iframe(page_for(run), height=950)
    st.subheader("Who reacted, and why")
    st.markdown(ui.people_cards(run["people"], run["gaps"]), unsafe_allow_html=True)
    st.download_button("Download this result", json.dumps(run, indent=2),
                       file_name="simulacra-run.json", key="dl-" + where, on_click="ignore")


st.set_page_config(page_title="Simulacra", layout="wide")
ui.apply()
ui.hero()

with st.expander("How every claim is checked"):
    st.markdown(
        "- Every complaint is a quote that must appear, word for word and in order, "
        "on the page it came from (6 words or more). Quotes that cannot be found are dropped.\n"
        "- The verdict's evidence is checked the same way (4 words or more), and a second check "
        "asks whether the quote really says the product offers the feature.\n"
        "- An angle can only cite complaint numbers that exist, and a simulated person can change "
        "their mind only if the complaint they cite is one the angle fixes. The people and their "
        "reasons are simulated, not a poll."
    )

saved, live = st.tabs(["Saved examples", "Try your idea"])

with live:
    idea = st.text_input("Describe your idea", placeholder="an app to ...").strip()
    country = st.selectbox("Country", COUNTRIES)
    state = st.selectbox("State", ["Any"] + STATES) if country == "India" else "Any"
    district = st.text_input("District or city (optional)", max_chars=60).strip()
    region = ", ".join(x for x in (district, "" if state == "Any" else state,
                                   "" if country == "Anywhere" else country) if x)
    if idea:
        st.caption("Search wording: " + (f"{idea} in {region}" if region else idea))
    slot = st.empty()
    if st.button("Run"):
        full = f"{idea} in {region}" if region else idea
        key = full.lower()
        problem = problem_with(idea)
        if problem:
            st.error(problem)
        elif key in store()["results"]:
            st.info("Someone already ran this idea today, so this is the saved result.")
            show(store()["results"][key], "live")
        elif runs_left() <= 0:
            st.warning("The daily limit of live runs has been reached. See the saved examples tab.")
        else:
            store()["runs"] += 1
            try:
                import pipeline

                with st.status("Starting", expanded=True) as status:
                    result = pipeline.run(full, progress=lambda m: (status.update(label=m), st.write(m)))
                    status.update(label="Done", state="complete")
                store()["results"][key] = result
                show(result, "live")
            except Exception as e:
                if e.__class__.__name__ == "PipelineError":
                    st.error(str(e))
                else:
                    st.error("The live run failed, possibly because a daily limit was reached. Please try the saved examples.")
    slot.caption(f"Live runs left today: {max(runs_left(), 0)}. A run takes about 2 minutes.")

with saved:
    st.info("These are saved runs from real searches, not a live run.")
    runs = {}
    for path in sorted(glob.glob("examples/*.json")):
        run = json.load(open(path, encoding="utf-8"))
        runs[run["idea"]] = run
    show(runs[st.selectbox("Idea", list(runs))], "saved")