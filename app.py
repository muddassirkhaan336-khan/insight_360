# ==================================================
# 🧠 Insight360 – Personality Analyzer
# ==================================================
import datetime
import math
import os
import time

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import json
import joblib
import engine as E

st.set_page_config(page_title="Insight360", page_icon="🧠", layout="wide")

GREEN, LIGHT_GREEN, BROWN, TAN, BG = "#2d6a4f", "#52b788", "#7f5539", "#b08968", "#2d2d2d"

# ==================================================
# STYLE + ANIMATIONS
# ==================================================
st.markdown("""
<style>
@keyframes gradientMove {0%{background-position:0% 50%}50%{background-position:100% 50%}100%{background-position:0% 50%}}
@keyframes fadeUp {from{opacity:0;transform:translateY(24px)}to{opacity:1;transform:translateY(0)}}
@keyframes grow {from{width:0}to{width:var(--w)}}
@keyframes pop {0%{opacity:0;transform:scale(.3) rotate(-8deg)}70%{transform:scale(1.12) rotate(2deg)}100%{opacity:1;transform:scale(1) rotate(0)}}
@keyframes pulse {0%{box-shadow:0 0 0 0 rgba(82,183,136,.55)}70%{box-shadow:0 0 0 16px rgba(82,183,136,0)}100%{box-shadow:0 0 0 0 rgba(82,183,136,0)}}
@keyframes float {0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}

.main-title{font-size:3rem;font-weight:800;text-align:center;margin:0;
  background:linear-gradient(90deg,#52b788,#b08968,#52b788,#b08968);background-size:300% 300%;
  -webkit-background-clip:text;-webkit-text-fill-color:transparent;animation:gradientMove 6s ease infinite;}
.sub-title{text-align:center;color:#bdbdbd;margin-bottom:1.2rem;animation:fadeUp .9s ease both;}
.brain{display:inline-block;animation:float 3s ease-in-out infinite;}

.hero{background:linear-gradient(135deg,#2d6a4f 0%,#1f1f1f 70%);border:1px solid #52b78855;border-radius:20px;
  padding:28px;text-align:center;animation:fadeUp .8s ease both;margin-bottom:18px;}
.letters{display:flex;gap:14px;justify-content:center;flex-wrap:wrap;margin:10px 0 6px;}
.letter{background:#1f1f1f;border:2px solid #52b788;border-radius:16px;padding:10px 22px;min-width:96px;opacity:0;
  animation:pop .7s cubic-bezier(.2,1.2,.3,1) forwards;}
.letter b{display:block;font-size:2.8rem;color:#52b788;line-height:1.1}
.letter span{font-size:.78rem;color:#cfcfcf;letter-spacing:.06em;text-transform:uppercase}
.archetype{font-size:1.5rem;font-weight:700;margin-top:10px}
.tagline{color:#d0d0d0;font-style:italic}

.card{background:#2d2d2d;border-radius:14px;padding:16px 18px;border:1px solid #3d3d3d;margin-bottom:12px;animation:fadeUp .7s ease both;}
.card h4{margin:0 0 6px 0}
.bar-row{margin:9px 0}
.bar-head{display:flex;justify-content:space-between;font-size:.92rem;margin-bottom:3px}
.bar-bg{background:#1f1f1f;border-radius:10px;height:14px;overflow:hidden}
.bar-fill{height:100%;border-radius:10px;width:0;animation:grow 1.3s cubic-bezier(.2,.8,.2,1) forwards;}
.badge{padding:2px 10px;border-radius:12px;font-size:.75rem;font-weight:700;color:#fff}
.b-elite{background:#2d6a4f}.b-avg{background:#b7791f}.b-low{background:#a4343a}
.career{display:flex;justify-content:space-between;align-items:center}
.pct{font-size:1.6rem;font-weight:800;color:#52b788}
.phase{border-left:4px solid #52b788;padding:6px 14px;margin:8px 0;background:#262626;border-radius:0 10px 10px 0;animation:fadeUp .7s ease both;}

div.stButton>button[kind="primary"]{background:linear-gradient(90deg,#2d6a4f,#52b788);border:none;font-weight:800;
  font-size:1.15rem;padding:.7rem 1rem;border-radius:14px;animation:pulse 2.2s infinite;transition:transform .2s;}
div.stButton>button[kind="primary"]:hover{transform:scale(1.03);}
[data-testid="stMetric"]{background:#2d2d2d;border:1px solid #3d3d3d;border-radius:14px;padding:12px 16px;animation:fadeUp .7s ease both;}

@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;800&family=Poppins:wght@400;500;600&display=swap');
html, body, [class*="css"] {font-family:'Poppins',sans-serif;}
.main-title{font-family:'Playfair Display',Georgia,serif !important;font-size:3.4rem !important;letter-spacing:.5px;line-height:1.1;}
.sub-title{font-size:1rem !important;}
.sec{display:flex;align-items:center;gap:16px;margin:34px 0 14px;padding-bottom:12px;border-bottom:3px solid transparent;
  border-image:linear-gradient(90deg,#52b788,#b08968,transparent) 1;animation:fadeUp .7s ease both;}
.sec-ico{background:linear-gradient(135deg,#2d6a4f,#52b788);border-radius:16px;padding:7px 12px;font-size:1.5rem;line-height:1.1;box-shadow:0 6px 18px rgba(82,183,136,.25);}
.sec h2{font-family:'Playfair Display',Georgia,serif;font-size:1.9rem;font-weight:800;margin:0;padding:0;color:#f6f1e7;line-height:1.15;}
.sec p{margin:2px 0 0;color:#a9b8ae;font-size:.92rem;}
.job{background:linear-gradient(160deg,#2d6a4f 0%,#262626 75%);border:1px solid #52b78866;border-radius:18px;padding:20px 16px;text-align:center;animation:fadeUp .8s ease both;height:100%;}
.job-medal{font-size:2.4rem;animation:float 3s ease-in-out infinite}
.job-name{font-family:'Playfair Display',Georgia,serif;font-size:1.35rem;font-weight:700;margin:6px 0;min-height:3.4rem;display:flex;align-items:center;justify-content:center;}
.job .pct{font-size:2.6rem;line-height:1}
.job-why{margin-top:12px;font-size:.88rem;color:#d4e6da;background:#1f1f1f88;border-radius:10px;padding:8px 10px;}
.super{background:linear-gradient(90deg,#b0896833,#52b78833);border:1px solid #b0896866;border-radius:14px;padding:12px 18px;margin-bottom:14px;font-size:1.05rem;animation:fadeUp .7s ease both;}
.mission{background:#2d2d2d;border:1px solid #3d3d3d;border-top:5px solid #52b788;border-radius:16px;padding:18px 16px;animation:fadeUp .8s ease both;height:100%;}
.m-emoji{font-size:2.2rem}.m-title{font-family:'Playfair Display',Georgia,serif;font-size:1.3rem;font-weight:700;margin:2px 0 10px;}
.m-bar{position:relative;background:#1f1f1f;height:12px;border-radius:8px;margin:6px 0 4px;}
.m-now{height:100%;border-radius:8px;width:0;background:linear-gradient(90deg,#b08968,#52b788);animation:grow 1.4s ease forwards;}
.m-goal{position:absolute;top:-4px;width:4px;height:20px;background:#e9c46a;border-radius:3px;}
.m-score{font-weight:700;color:#52b788;margin-bottom:10px}.m-score span{color:#e9c46a;font-weight:500;font-size:.9rem}
.m-line{font-size:.92rem;margin:6px 0;color:#e8e8e8}
.m-badge{margin-top:12px;background:#52b78822;border:1px dashed #52b788;border-radius:10px;padding:6px 10px;font-size:.85rem;text-align:center;color:#b7e4c7;}

div[data-testid="stSlider"]{background:linear-gradient(135deg,#2d2d2d 0%,#262b28 100%);border:1px solid #3d3d3d;border-left:6px solid #52b788;
  border-radius:14px;padding:10px 18px 2px;margin-bottom:10px;box-shadow:0 4px 14px rgba(0,0,0,.25);transition:transform .2s,border-color .2s;}
div[data-testid="stSlider"]:hover{transform:translateX(4px);border-left-color:#e9c46a;}
div[data-testid="stSlider"] label p{font-size:1rem !important;font-weight:600 !important;color:#ffffff !important;line-height:1.5;
  background:linear-gradient(transparent 62%,rgba(82,183,136,.45) 62%);display:inline;padding:0 4px;}

/* ---------- TABS ---------- */
[data-testid="stTabs"] [role="tablist"]{gap:4px;border-bottom:2px solid #3a3a3a;}
[data-testid="stTab"]{height:auto !important;padding:8px 14px !important;border-radius:10px 10px 0 0;border:none !important;outline:none !important;box-shadow:none !important;transition:background .25s;}
[data-testid="stTab"]:focus,[data-testid="stTab"]:focus-visible{outline:none !important;box-shadow:none !important;}
[data-testid="stTab"] p{font-family:'Poppins',sans-serif !important;font-size:1.12rem !important;font-weight:600 !important;margin:0;}
[data-testid="stTab"] [data-testid="stMarkdownContainer"]{line-height:1.2;}
[data-testid="stTab"]:hover{background:#52b78814;}
[data-testid="stTab"]:hover p{color:#e9c46a;}
[data-testid="stTab"][aria-selected="true"]{background:linear-gradient(180deg,#52b78824,transparent);}
[data-testid="stTab"][aria-selected="true"] p{color:#52b788 !important;}
[data-testid="stTab"] > div[data-rac]{background-color:#52b788 !important;height:3px !important;border-radius:3px;}
[data-testid="stTabs"] [data-testid="stTabs"] [data-testid="stTab"]{padding:6px 9px !important;}
[data-testid="stTabs"] [data-testid="stTabs"] [data-testid="stTab"] p{font-size:.84rem !important;font-weight:600 !important;}

/* ---------- SLIDER 0-100 (new design: dark track, soft-blue fill, glowing knob, value bubble) ---------- */
[data-testid="stSlider"] [role="group"]{padding-top:20px !important;padding-bottom:0 !important;}
[data-testid="stSlider"] [data-orientation="horizontal"][style]{height:22px !important;padding:8px 0 !important;}
[data-testid="stSlider"] [data-orientation="horizontal"][style] > div:first-child{position:relative;overflow:visible !important;height:10px !important;border-radius:10px !important;
  background-image:none !important;background-color:#1a2333 !important;border:1px solid #2b3a54;box-shadow:inset 0 1px 3px rgba(0,0,0,.65);}
[data-testid="stSlider"] [data-orientation="horizontal"][style] > div:first-child::before{content:"";position:absolute;left:0;top:0;bottom:0;width:0;border-radius:10px;
  background:linear-gradient(90deg,#5b7396,#a9bdd9);box-shadow:0 0 8px rgba(143,168,200,.55);transition:width .12s ease;}
[data-testid="stSlider"] [data-orientation="horizontal"][style] > div:nth-child(2){width:20px !important;height:20px !important;box-sizing:border-box;background:#e9effa !important;border:none !important;
  box-shadow:0 0 0 3px rgba(143,168,200,.35),0 0 14px rgba(169,189,217,.85) !important;transition:transform .15s,box-shadow .15s;cursor:grab;}
[data-testid="stSlider"] [data-orientation="horizontal"][style] > div:nth-child(2):hover{transform:translate(-50%,-50%) scale(1.15) !important;box-shadow:0 0 0 5px rgba(143,168,200,.4),0 0 20px #a9bdd9 !important;}
[data-testid="stSliderThumbValue"]{top:-28px !important;left:50% !important;transform:translateX(-50%) !important;bottom:auto !important;background:#141c2b;border:1px solid #8fa8c8;
  border-radius:12px;padding:0 12px;white-space:nowrap;box-shadow:0 0 8px rgba(143,168,200,.35);}
[data-testid="stSliderThumbValue"] p{font-size:.82rem !important;font-weight:700 !important;color:#fff !important;margin:0 !important;}
[data-testid="stSliderTickBar"]{display:none !important;}
[data-testid="stSlider"]::after{content:"0 100";display:block;text-align:justify;text-align-last:justify;padding:0 0 3px 1px;font-size:.68rem;font-weight:600;color:#8a97ad;}
.block-container{padding-top:2.2rem !important;}
.main-title{font-size:2.5rem !important;}
.sub-title{margin-bottom:.3rem !important;font-size:.9rem !important;}
[data-testid="stTabs"] [data-testid="stVerticalBlock"]{gap:.4rem !important;}
div[data-testid="stSlider"]{padding:4px 14px 0 !important;margin-bottom:0 !important;}
div[data-testid="stSlider"] label{min-height:0 !important;margin:0 !important;padding:0 !important;}
div[data-testid="stSlider"] label p{font-size:.86rem !important;line-height:1.25 !important;}
</style>
""", unsafe_allow_html=True)

st.markdown("<style>" + "\n".join(
    '[data-testid="stSlider"] [data-orientation="horizontal"][style]:has(> div[style*="left: %d%%"]) > div:first-child::before{width:%d%%;}' % (v, v)
    for v in range(101)) + "</style>", unsafe_allow_html=True)

st.markdown('<h1 class="main-title"><span class="brain">🧠</span> Insight360</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-title">Big Five personality · AI archetype · World comparison · Career match · Growth missions</p>', unsafe_allow_html=True)

def dark_layout(fig, height=380, **kw):
    fig.update_layout(paper_bgcolor=BG, plot_bgcolor=BG, font_color="white", height=height,
                      margin=dict(l=10, r=20, t=50, b=10), **kw)
    return fig


def bar_html(label, pct, color, delay=0.0, right=None, badge=None):
    right = right if right is not None else f"{pct:.0f}%"
    b = f' <span class="badge {badge[1]}">{badge[0]}</span>' if badge else ""
    return (f'<div class="bar-row"><div class="bar-head"><span>{label}{b}</span><b>{right}</b></div>'
            f'<div class="bar-bg"><div class="bar-fill" style="--w:{pct:.0f}%;background:{color};'
            f'animation-delay:{delay:.2f}s"></div></div></div>')



def section_title(icon, title, sub=""):
    st.markdown(f'<div class="sec"><div class="sec-ico">{icon}</div><div><h2>{title}</h2>'
                f'<p>{sub}</p></div></div>', unsafe_allow_html=True)


def quality_rings(scores):
    """Dashboard of 10 progress rings - one ring per quality, colour shows the level."""
    names = list(scores.keys()); cols = 5
    fig = go.Figure()
    for i, name in enumerate(names):
        sc = float(scores[name]); col = level(sc)[2]
        row, c = divmod(i, cols)
        x0, x1 = c / cols + 0.012, (c + 1) / cols - 0.012
        y0, y1 = (0.54, 0.97) if row == 0 else (0.06, 0.49)
        fig.add_trace(go.Pie(values=[sc, 100 - sc], hole=0.74, sort=False, direction="clockwise", rotation=0,
                             marker=dict(colors=[col, "#3a3a3a"], line=dict(color=BG, width=2)), textinfo="none",
                             hovertemplate=f"<b>{name}</b><br>{sc:.0f}%<extra></extra>", showlegend=False,
                             domain=dict(x=[x0, x1], y=[y0, y1])))
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        fig.add_annotation(x=cx, y=cy, text=f"<b>{sc:.0f}%</b>", showarrow=False, font=dict(size=20, color=col), xref="paper", yref="paper", xanchor="center", yanchor="middle")
        fig.add_annotation(x=cx, y=y0 + 0.01, text=name, showarrow=False, font=dict(size=12, color="#e6e6e6"), xref="paper", yref="paper", xanchor="center", yanchor="top")
    return dark_layout(fig, 430)



level = E.level
NORMS = E.load_norms()
if NORMS is None:
    st.error("insight360_norms.json not found. Run `python train_model.py data-final.csv` once, then restart.")
    st.stop()
TR, TN, QS = E.TRAITS, E.TNAME, E.QUESTIONS
ITEM_IDS = [q["id"] for t in TR for q in QS[t]]
ARCH = NORMS["archetypes"]
cname = E.cname
BLUE = "#8fa8c8"
PAL = ["#52b788", "#b08968", "#74c69d", "#d9a441", "#8fa8c8", "#d2555c", "#95d5b2", "#c9ada7"]


@st.cache_resource(show_spinner="Loading AI model…")
def get_clf():
    try:
        return joblib.load(os.path.join(E.HERE, "insight360_model.joblib"))
    except Exception:  # version mismatch -> nearest-archetype fallback keeps the app working
        return None


def analyse(name, country):
    vec = E.vector_from_answers({k: st.session_state[k] for k in ITEM_IDS})
    sc, fc = E.trait_scores(vec), E.facet_scores(vec)
    clf = get_clf()
    if clf is not None:
        p = clf.predict_proba(vec.reshape(1, -1))[0]; idx, conf = int(clf.classes_[int(np.argmax(p))]), float(p.max())
    else:
        idx, conf, _ = E.archetype(NORMS, sc)
    pct = {t: E.percentile(NORMS, t, s) for t, s in sc.items()}
    secs = time.time() - st.session_state.get("t_start", time.time())
    return dict(name=name or "Explorer", country=country, arch=idx, confidence=min(99.0, conf * 100), scores=sc, facets=fc,
                pct=pct, careers=E.top_careers(sc), cats={f"{E.CAT_ICON[t]} {TN[t]}": sc[t] for t in TR},
                secs=secs, speed_pct=float(np.interp(secs, NORMS["time_pct"], np.arange(101))), date=datetime.date.today().isoformat())


def build_report(r):
    nm, tg, stg, wo = E.describe(NORMS, r["arch"])
    low = sorted(r["facets"].items(), key=lambda x: x[1])[:3]
    L = ["=" * 56, "        INSIGHT360 – PERSONALITY REPORT", "=" * 56, f"Name : {r['name']}", f"Date : {r['date']}", f"Country (compared with): {cname(r['country'])}", f"testelapse: {r['secs']:.0f} s", "",
         f"ARCHETYPE     : {nm}", f"AI CONFIDENCE : {r['confidence']:.0f}%", f"Summary       : {tg}", f"Strength      : {stg}",
         f"Watch-out     : {wo}", "", "BIG FIVE SCORES (percentile among {:,} people)".format(NORMS["rows_clean"])]
    L += [f"  {TN[t]:<22}{s:5.0f}/100   (higher than {r['pct'][t]:.0f}% of people)" for t, s in r["scores"].items()]
    L += ["", "QUALITY SCORES"] + [f"  {t:<22}{s:5.0f}%  [{level(s)[0]}]" for t, s in sorted(r["facets"].items(), key=lambda x: -x[1])]
    L += ["", "TOP 3 CAREER MATCHES"] + [f"  {i+1}. {c:<34}{v['fit']:5.0f}%   (fits: {', '.join(v['why'])})" for i, (c, v) in enumerate(r["careers"].items())]
    L += ["", "YOUR 3 POWER-UP MISSIONS"]
    for t, sc in low:
        e, d, w, b = E.MISSIONS[t]
        L += [f"  * {t} ({sc:.0f}% -> goal {min(100, sc+15):.0f}%)", f"      Daily  : {d}", f"      Weekly : {w}", f"      Badge  : {b}"]
    return "\n".join(L + ["", "Note: self-assessment for reflection and learning – not a clinical or hiring tool.", "=" * 56])


def dumbbell(sc):
    fig = go.Figure(); names = [f"{t} · {TN[t]}" for t in TR]
    for j, t in enumerate(TR):
        fig.add_trace(go.Scatter(x=[NORMS["mean"][j], sc[t]], y=[names[j]] * 2, mode="lines", line=dict(color="#6b7f75", width=4), showlegend=False))
    fig.add_trace(go.Scatter(x=NORMS["mean"], y=names, mode="markers", name="World average", marker=dict(size=16, color=TAN, symbol="diamond")))
    fig.add_trace(go.Scatter(x=[sc[t] for t in TR], y=names, mode="markers+text", name="You", text=[f"{sc[t]:.0f}" for t in TR], textposition="top center",
                             marker=dict(size=20, color=LIGHT_GREEN)))
    fig.update_xaxes(range=[0, 100], title="Score (0–100)"); fig.update_yaxes(autorange="reversed")
    return dark_layout(fig, 380)


def sunburst(facets):
    ids, par, lab, val, col = ["you"], [""], ["You"], [0], ["#3d4f3f"]
    for t in TR:
        fs = [(n, facets[n]) for n, (tt, _) in E.FACETS.items() if tt == t]
        ids.append(t); par.append("you"); lab.append(f"{t} · {TN[t]}"); val.append(0); col.append("#3d4f3f")
        for n, v in fs: ids.append(n); par.append(t); lab.append(f"{n} {v:.0f}%"); val.append(max(v, 1)); col.append(level(v)[2])
    fig = go.Figure(go.Sunburst(ids=ids, parents=par, labels=lab, values=val, marker=dict(colors=col, line=dict(color=BG, width=2)), branchvalues="remainder", insidetextorientation="radial"))
    return dark_layout(fig, 520)


def distributions(sc):
    from plotly.subplots import make_subplots
    fig = make_subplots(rows=1, cols=5, subplot_titles=[f"{t}" for t in TR])
    for j, t in enumerate(TR):
        h = np.array(NORMS["hist"][t], float); x = np.arange(2.5, 100, 5)
        fig.add_trace(go.Scatter(x=x, y=h / h.sum() * 100, mode="lines", fill="tozeroy", line=dict(color="#52b788", shape="spline"), showlegend=False), row=1, col=j + 1)
        fig.add_vline(x=sc[t], line_color="#e9c46a", line_width=3, row=1, col=j + 1)
        fig.add_annotation(x=sc[t], y=h.max() / h.sum() * 100, text=f"{r['pct'][t]:.0f}%", showarrow=False, yshift=14, font=dict(color="#e9c46a", size=13), row=1, col=j + 1)
    fig.update_yaxes(showticklabels=False)
    return dark_layout(fig, 300)


def radar(series, height=380):
    fig = go.Figure()
    for nm, vals, col in series:
        fig.add_trace(go.Scatterpolar(r=vals + vals[:1], theta=[TN[t] for t in TR] + [TN[TR[0]]], name=nm, fill="toself", opacity=.55, line=dict(color=col)))
    fig.update_layout(polar=dict(bgcolor="#262626", radialaxis=dict(range=[0, 100], gridcolor="#444"), angularaxis=dict(gridcolor="#444")))
    return dark_layout(fig, height)


# ==================================================
# SIDEBAR
# ==================================================
st.session_state.setdefault("t_start", time.time())
with st.sidebar:
    st.header("👤 Profile")
    user_name = st.text_input("Your name (for the report)", placeholder="e.g. Hamza Ali", key="user_name")
    cl = list(NORMS["countries"].keys())
    user_country = st.selectbox("Compare me with people from (country)", cl, format_func=cname, index=cl.index("GB") if "GB" in cl else 0, key="user_country")
    st.caption("Tip: answer honestly – how you ARE, not how you want to be.")

    def reset_all():
        for k in ITEM_IDS: st.session_state[k] = 50
        for k in E.QUICK_ITEMS: st.session_state["qk_" + k] = 50
        st.session_state["user_name"] = ""; st.session_state["t_start"] = time.time()
        for k in ("result", "celebrate", "quick"): st.session_state.pop(k, None)

    st.button("🔄 New person / Reset", on_click=reset_all, width="stretch")

tab_assess, tab_world, tab_lab, tab_data = st.tabs(["🧭 Personality Assessment", "🌍 World Compare", "🤖 AI Lab (ML)", "📊 Data Explorer"])
r = st.session_state.get("result")

# ==================================================
# TAB 1 – ASSESSMENT
# ==================================================
with tab_assess:
    st.caption("Slide each statement: 0 = Disagree · 50 = Neutral · 100 = Agree  ·  each statement keeps its original dataset variable code (e.g. EXT1) and is stored on the original 1–5 scale")
    cat_tabs = st.tabs([f"{E.CAT_ICON[t]} {t} · {TN[t]}" for t in TR])
    for ct, t in zip(cat_tabs, TR):
        with ct:
            for i, q in enumerate(QS[t], 1):
                st.slider(f"{q['id']} · {q['text']}", 0, 100, 50, step=1, key=q["id"])
    st.write("")
    go_btn = st.button("🚀 GENERATE MY PERSONALITY PROFILE", type="primary", width="stretch")

    if go_btn:
        box, prog = st.empty(), st.progress(0)
        steps = ["👥 Reading your social energy…", "🧘 Measuring emotional balance…", "💚 Sensing warmth & empathy…",
                 "🎯 Checking order & drive…", "💡 Mapping ideas & imagination…", "🤖 Matching you with 597,204 people…"]
        for i, s in enumerate(steps):
            box.info(s)
            for p in range(int(i * 100 / 6), int((i + 1) * 100 / 6) + 1, 4):
                prog.progress(min(p, 100)); time.sleep(0.04)
        box.empty(); prog.empty()
        r = st.session_state["result"] = analyse(user_name, user_country)
        st.session_state["celebrate"] = True

    if r:
        if st.session_state.pop("celebrate", False) and r["confidence"] >= 70:
            st.balloons()
        nm, tagline, strengths, watch = E.describe(NORMS, r["arch"])
        st.markdown("---")
        sc = r["scores"]
        lt = "".join(f'<div class="letter" style="animation-delay:{i*.25:.2f}s"><b>{L}</b><span>{"High" if sc[t]>=60 else "Low" if sc[t]<=40 else "Balanced"} {TN[t].split()[-1]}</span></div>'
                     for i, (L, t) in enumerate(zip("OCEAS", ["OPN", "CSN", "EXT", "AGR", "EST"])))
        st.markdown(f"""<div class="hero"><div style="color:#bdbdbd">{r['name']}, your personality archetype is</div><div class="letters">{lt}</div>
          <div class="archetype">{nm}</div><div class="tagline">“{tagline}”</div>
          <div style="color:#9aa;font-size:.8rem;margin-top:6px">{ARCH[r['arch']]['share']}% of people share this archetype</div></div>""", unsafe_allow_html=True)

        section_title("📌", "Your Key Scores", "AI confidence and your five Big Five scores vs the average person")
        k = st.columns(6); k[0].metric("🎯 AI Confidence", f"{r['confidence']:.0f}%")
        for j, (col, t) in enumerate(zip(k[1:], TR)):
            col.metric(f"{t} · {TN[t]}", f"{sc[t]:.0f}%", delta=f"{sc[t]-NORMS['mean'][j]:+.0f} vs average")

        c1, c2 = st.columns([1, 1.2])
        with c1:
            g = go.Figure(go.Indicator(mode="gauge+number", value=r["confidence"], title={"text": "AI Confidence Score"}, number={"suffix": "%"},
                gauge={"axis": {"range": [0, 100]}, "bar": {"color": LIGHT_GREEN},
                       "steps": [{"range": [0, 60], "color": "#4a3a2e"}, {"range": [60, 80], "color": "#3d4f3f"}, {"range": [80, 100], "color": "#2d6a4f"}]}))
            st.plotly_chart(dark_layout(g, 300), width="stretch")
            st.caption("How clearly your answers point to one archetype (gradient-boosting model, 91.6% accurate on unseen people).")
        with c2:
            st.markdown("##### ⚖️ Your five dimensions")
            html = ""
            for i, t in enumerate(TR):
                p = sc[t]; w, l = E.POLES[t] if p >= 50 else E.POLES[t][::-1]; s_ = max(p, 100 - p)
                html += bar_html(f"{w} <span style='color:#888'>vs {l}</span>", s_, f"linear-gradient(90deg,{GREEN},{LIGHT_GREEN})", i * .2, right=f"{s_:.0f}%")
            st.markdown(f'<div class="card">{html}</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="card"><h4>💪 Strength</h4>{strengths}<br><br><h4>⚠️ Watch-out</h4>{watch}</div>', unsafe_allow_html=True)

        section_title("⚖️", "You vs The World", "Each dataset trait code: your score (green) against the average of 597,204 people (diamond)")
        st.plotly_chart(dumbbell(sc), width="stretch")

        section_title("🎯", "Your Personality Profile", "Your 5 trait codes (inner ring) split into 10 qualities (outer ring) – colour shows Elite, Average or Needs Improvement")
        st.plotly_chart(sunburst(r["facets"]), width="stretch")
        st.caption("🟢 Elite (80%+)    🟡 Average (60–79%)    🔴 Needs Improvement (below 60%)")

        section_title("🏅", "Strength Meter", "Elite, Average or Needs Improvement for every quality")
        mc = st.columns(2); items = sorted(r["facets"].items(), key=lambda x: -x[1])
        for idx, col in enumerate(mc):
            html = "".join(bar_html(t, s, level(s)[2], j * .15, badge=(level(s)[0], level(s)[1])) for j, (t, s) in enumerate(items[idx::2]))
            col.markdown(f'<div class="card">{html}</div>', unsafe_allow_html=True)

        section_title("🏆", "Where You Rank", "Where your score sits among the real people who took the same test")
        st.plotly_chart(distributions(sc), width="stretch")
        st.caption("Green curve = how 597,204 people score. Gold line = you; the % is the share of people you score higher than.")
        st.caption(f"⏱️ testelapse = {r['secs']:.0f} s ({r['secs']/60:.1f} min) – faster than {100-r['speed_pct']:.0f}% of test-takers (careful readers tend to score a little higher on Conscientiousness).")

        section_title("💼", "Your Top 3 Careers", f"Picked from {len(E.CAREERS)} careers – the ones that fit your Big Five profile best")
        medals = ["🥇", "🥈", "🥉"]; cc = st.columns(3)
        for i, (career, v) in enumerate(r["careers"].items()):
            cc[i].markdown(f'<div class="job" style="animation-delay:{i*.25}s"><div class="job-medal">{medals[i]}</div><div class="job-name">{career}</div>'
                           f'<div class="pct">{v["fit"]:.0f}%</div><small>match</small><div class="job-why">Why it fits: <b>{v["why"][0]}</b> &amp; <b>{v["why"][1]}</b></div></div>', unsafe_allow_html=True)

        best = max(r["facets"].items(), key=lambda x: x[1])
        section_title("🚀", "Your 3 Power-Up Missions", "Small daily steps for your 3 weakest qualities – about 15 minutes a day")
        st.markdown(f'<div class="super">⭐ Your superpower is <b>{best[0]}</b> ({best[1]:.0f}%). Use it to power every mission below.</div>', unsafe_allow_html=True)
        mc = st.columns(3)
        for i, (t, s_) in enumerate(sorted(r["facets"].items(), key=lambda x: x[1])[:3]):
            emo, daily, weekly, badge = E.MISSIONS[t]; goal = min(100, s_ + 15)
            mc[i].markdown(f'<div class="mission" style="animation-delay:{i*.25}s"><div class="m-emoji">{emo}</div><div class="m-title">{t}</div>'
                           f'<div class="m-bar"><div class="m-now" style="--w:{s_:.0f}%"></div><div class="m-goal" style="left:{goal:.0f}%"></div></div>'
                           f'<div class="m-score">{s_:.0f}% <span>→ goal {goal:.0f}%</span></div><div class="m-line">🔥 <b>Daily:</b> {daily}</div>'
                           f'<div class="m-line">🏆 <b>Weekly:</b> {weekly}</div><div class="m-badge">🎖️ Unlock the “{badge}” badge</div></div>', unsafe_allow_html=True)
        st.caption("After 30 days, retake the test and see how far your bars moved.")

        section_title("📄", "Take It With You", "Download your report or your scores")
        d1, d2 = st.columns(2)
        d1.download_button("📄 Download Personality Report", build_report(r), file_name=f"Insight360_Report_{r['name']}.txt", mime="text/plain", width="stretch")
        csv = pd.DataFrame({"Quality": list(r["scores"].values()) and [TN[t] for t in TR] + list(r["facets"]),
                            "Score": [round(v, 1) for v in list(r["scores"].values()) + list(r["facets"].values())]}).to_csv(index=False)
        d2.download_button("📊 Download Scores (CSV)", csv, file_name=f"Insight360_Scores_{r['name']}.csv", mime="text/csv", width="stretch")

        with st.expander("🔬 Your answers as original dataset variables (1–5 scale)"):
            tm = E.original_trait_means(E.vector_from_answers({k: st.session_state[k] for k in ITEM_IDS}))
            st.caption("Trait codes on the dataset's own 1–5 scale (after reverse-keying; EST is the dataset's neuroticism-keyed scale): " + " · ".join(f"{t} = {v:.2f}" for t, v in tm.items()))
            ot = pd.DataFrame(E.original_table({k: st.session_state[k] for k in ITEM_IDS}))
            st.dataframe(ot, hide_index=True, width="stretch", height=360)
            st.download_button("⬇️ Download original variables (CSV)", ot.to_csv(index=False), file_name=f"Insight360_Original_Variables_{r['name']}.csv", mime="text/csv")

# ==================================================
# TAB 2 – WORLD COMPARE
# ==================================================
with tab_world:
    section_title("🌍", "Compare With The World", "Your scores against the world and against one country")
    if not r:
        st.info("Complete the assessment first (tab 1) – then come back here.")
    else:
        sc = r["scores"]; uc = st.session_state.get("user_country", r["country"]); cn = NORMS["countries"][uc]
        fig = go.Figure()
        for nm, vals, col in (("You", [sc[t] for t in TR], LIGHT_GREEN), (f"{E.COUNTRY_NAMES.get(uc, uc)} (n={cn['n']:,})", cn["mean"], BLUE), ("World", NORMS["mean"], TAN)):
            fig.add_trace(go.Bar(x=[f"{t} · {TN[t]}" for t in TR], y=vals, name=nm, marker_color=col, text=[f"{v:.0f}" for v in vals], textposition="outside"))
        fig.update_layout(barmode="group"); fig.update_yaxes(range=[0, 105])
        st.plotly_chart(dark_layout(fig, 420), width="stretch")
        st.caption(f"Country shown: {cname(uc)} – change it in the sidebar.")
        fig = go.Figure()
        for j, t in enumerate(TR):
            fig.add_trace(go.Scatter(x=NORMS["pct"][t], y=list(range(101)), mode="lines", name=f"{t} · {TN[t]}"))
            fig.add_trace(go.Scatter(x=[sc[t]], y=[r["pct"][t]], mode="markers", marker=dict(size=13, symbol="star", color="#e9c46a"), showlegend=False))
        fig.update_xaxes(title="Score (0–100)", range=[0, 100]); fig.update_yaxes(title="Percentile (%)")
        st.plotly_chart(dark_layout(fig, 380), width="stretch")
        st.caption("Cumulative curves for 597,204 people. Gold stars = you: read across to see the share of people you score higher than.")

# ==================================================
# TAB 3 – AI LAB
# ==================================================
with tab_lab:
    Q = NORMS["quick"]
    section_title("🤖", "Quick-10 Predictor", "Answer just 10 dataset variables – a ridge-regression model estimates all five Big Five scores")
    st.write(f"Trained on **{NORMS['rows_clean']:,}** clean test results. Accuracy (R²) per trait: "
             + " · ".join(f"{TN[t]} {Q['r2'][j]:.2f}" for j, t in enumerate(TR)))
    qc = st.columns(2)
    for i, iid in enumerate(Q["items"]):
        with qc[i % 2]:
            st.slider(f"{iid} · {E.ITEM_TEXT[iid]}", 0, 100, 50, step=1, key="qk_" + iid)
    if st.button("🔮 Predict my Big Five", type="primary", key="qk_btn"):
        with st.spinner("Running the model…"):
            st.session_state["quick"] = E.quick_predict(NORMS, {i: st.session_state["qk_" + i] for i in Q["items"]}); time.sleep(.5)
    qp = st.session_state.get("quick")
    if qp:
        html = "".join(bar_html(TN[t], qp[t], f"linear-gradient(90deg,{GREEN},{LIGHT_GREEN})", i * .15) for i, t in enumerate(TR))
        st.markdown(f'<div class="card"><h4>Predicted from 10 answers</h4>{html}</div>', unsafe_allow_html=True)
        if r:
            st.info("Compared with your full test: " + " · ".join(f"{TN[t]} {qp[t]-r['scores'][t]:+.0f}" for t in TR))
        st.caption("Openness is the hardest to predict from few items (R² ≈ 0.48). Treat this as a fast hint, not a diagnosis.")
    section_title("🧬", "The 8 Archetypes", "Found by K-Means clustering on the five scores – then a gradient-boosting model learns to recognise them")
    m = st.columns(3); m[0].metric("Clean responses", f"{NORMS['rows_clean']:,}"); m[1].metric("Classifier accuracy", f"{NORMS['clf_acc']*100:.1f}%"); m[2].metric("Archetypes", len(ARCH))
    fig = go.Figure(go.Pie(labels=[a["name"] for a in ARCH], values=[a["share"] for a in ARCH], hole=.5, marker=dict(colors=PAL, line=dict(color=BG, width=2))))
    st.plotly_chart(dark_layout(fig, 360), width="stretch")

# ==================================================
# TAB 4 – DATA EXPLORER
# ==================================================
with tab_data:
    section_title("📊", "Explore The Dataset", "Patterns in 597,204 test results (2016–2018, IPIP Big-Five markers)")
    cor = np.array(NORMS["corr"])
    fig = go.Figure(go.Heatmap(z=cor, x=[f"{t}" for t in TR], y=[f"{t}" for t in TR], zmin=-1, zmax=1, colorscale="RdBu", text=np.round(cor, 2), texttemplate="%{text}"))
    st.markdown("##### 🔗 How the five traits relate"); st.plotly_chart(dark_layout(fig, 420), width="stretch")
    pick = st.selectbox("Rank countries by", TR, format_func=lambda t: TN[t], key="rank_trait")
    j = TR.index(pick); cs = sorted(NORMS["countries"].items(), key=lambda kv: kv[1]["mean"][j])
    fig = go.Figure(go.Bar(y=[E.COUNTRY_NAMES.get(c, c) for c, _ in cs], x=[v["mean"][j] for _, v in cs], orientation="h",
                           marker_color=[LIGHT_GREEN if c == st.session_state.get("user_country") else "#3d6b57" for c, _ in cs]))
    fig.update_xaxes(range=[max(0, min(v["mean"][j] for _, v in cs) - 5), None])
    st.markdown(f"##### 🌐 {TN[pick]} by country ({len(NORMS["countries"])} countries with 1,500+ responses)"); st.plotly_chart(dark_layout(fig, 820), width="stretch")
    e = NORMS["speed_edges"]; lbl = [f"{e[i]/60:.0f}–{e[i+1]/60:.0f} min" for i in range(5)]
    fig = go.Figure([go.Scatter(x=lbl, y=[row[j] for row in NORMS["by_speed"]], name=TN[t], mode="lines+markers") for j, t in enumerate(TR)])
    st.markdown("##### ⏱️ Does test-taking speed relate to personality?"); st.plotly_chart(dark_layout(fig, 360), width="stretch")
    st.caption("Each point = one fifth of test-takers, sorted by time spent. Differences are small – speed says little about personality.")

# ==================================================
# HOW TO USE
# ==================================================
st.markdown("---")
with st.expander("📖 How To Use Insight360"):
    st.markdown("""
**Step 1** – Move each slider from 0 (Disagree) to 100 (Agree).
**Step 2** – Complete all 5 sections: 👥 Extraversion · 🧘 Emotional Stability · 💚 Agreeableness · 🎯 Conscientiousness · 💡 Openness.
**Step 3** – Click **🚀 GENERATE MY PERSONALITY PROFILE**.
**Step 4** – Read your archetype, AI confidence, rings, ranking, careers and missions; then compare with the 🌍 World, try the 🤖 AI Lab and explore the 📊 data.
**Step 5** – Download your report.
""")
    st.table(pd.DataFrame({"Score": ["0–20", "21–40", "41–60", "61–80", "81–100"], "Meaning": ["Very Low", "Low", "Average", "High", "Very High"]}))
    st.code("pip install -r requirements.txt\nstreamlit run app.py", language="bash")
st.caption("Insight360 · for self-reflection and learning – not a clinical, hiring or diagnostic tool.")
