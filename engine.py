"""Insight360 engine - scoring, norms, archetypes, careers. No Streamlit/Plotly needed (testable anywhere)."""
import json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
QUESTIONS = json.load(open(os.path.join(HERE, "questions.json"), encoding="utf-8"))
TRAITS = ["EXT", "EST", "AGR", "CSN", "OPN"]
TNAME = {"EXT": "Extraversion", "EST": "Emotional Stability", "AGR": "Agreeableness", "CSN": "Conscientiousness", "OPN": "Openness"}
CAT_ICON = {"EXT": "👥", "EST": "🧘", "AGR": "💚", "CSN": "🎯", "OPN": "💡"}
CAT_SUB = {"EXT": "Social energy", "EST": "Calm & mood", "AGR": "Warmth & empathy", "CSN": "Order & drive", "OPN": "Ideas & imagination"}
POLES = {"EXT": ("Extravert", "Introvert"), "EST": ("Steady", "Sensitive"), "AGR": ("Compassionate", "Direct"),
         "CSN": ("Organised", "Flexible"), "OPN": ("Curious", "Practical")}
NEG = {"EXT": [2, 4, 6, 8, 10], "EST": [2, 4], "AGR": [1, 3, 5, 7], "CSN": [2, 4, 6, 8], "OPN": [2, 4, 6]}
# 10 qualities = 2 facets per trait (5 items each)
FACETS = {"Sociability": ("EXT", [2, 3, 5, 6, 7]), "Spotlight Comfort": ("EXT", [1, 4, 8, 9, 10]),
          "Calm Under Stress": ("EST", [1, 2, 3, 4, 5]), "Mood Steadiness": ("EST", [6, 7, 8, 9, 10]),
          "Compassion": ("AGR", [1, 4, 5, 6, 9]), "Helpfulness": ("AGR", [2, 3, 7, 8, 10]),
          "Organisation": ("CSN", [2, 4, 6, 7, 9]), "Diligence": ("CSN", [1, 3, 5, 8, 10]),
          "Imagination": ("OPN", [3, 5, 6, 9, 10]), "Intellect": ("OPN", [1, 2, 4, 7, 8])}
QUICK_ITEMS = ["EXT1", "EXT2", "EST1", "EST4", "AGR4", "AGR7", "CSN1", "CSN7", "OPN3", "OPN6"]
ITEM_TEXT = {q["id"]: q["text"] for qs in QUESTIONS.values() for q in qs}

ADJ = {"EXT": ("Outgoing", "Reserved"), "EST": ("Calm", "Sensitive"), "AGR": ("Kind", "Frank"),
       "CSN": ("Organised", "Spontaneous"), "OPN": ("Curious", "Practical")}
NOUN = {"EXT": ("Spark", "Observer"), "EST": ("Rock", "Feeler"), "AGR": ("Heart", "Challenger"),
        "CSN": ("Architect", "Free Spirit"), "OPN": ("Explorer", "Realist")}
STRENGTH = {("EXT", 1): "Energises groups and starts conversations easily", ("EXT", 0): "Thinks before speaking and listens deeply",
            ("EST", 1): "Stays calm and steady when pressure rises", ("EST", 0): "Notices emotions and risks others overlook",
            ("AGR", 1): "Builds trust and makes people feel at ease", ("AGR", 0): "Honest, direct and hard to manipulate",
            ("CSN", 1): "Reliable, organised and finishes what they start", ("CSN", 0): "Adaptable and comfortable with change",
            ("OPN", 1): "Imaginative, curious and full of ideas", ("OPN", 0): "Practical, grounded and focused on what works"}
WATCH = {("EXT", 1): "May talk more than listen", ("EXT", 0): "May hold back ideas in big groups",
         ("EST", 1): "May under-react to real warning signs", ("EST", 0): "Stress and worry can build up quickly",
         ("AGR", 1): "May avoid necessary conflict", ("AGR", 0): "Can come across as blunt or distant",
         ("CSN", 1): "Can become rigid or over-plan", ("CSN", 0): "Deadlines and details may slip",
         ("OPN", 1): "May start more ideas than they finish", ("OPN", 0): "May resist new methods too long"}

MISSIONS = {
 "Sociability": ("🗣️", "Start one friendly conversation with someone new", "Join one group event or club session", "Social Spark"),
 "Spotlight Comfort": ("🎤", "Share one opinion out loud in a meeting or class", "Present or speak for 3 minutes to a small group", "Stage Ready"),
 "Calm Under Stress": ("🌬️", "Do 5 minutes of slow breathing before your busiest task", "Write down 3 worries and one action for each", "Cool Head"),
 "Mood Steadiness": ("🌤️", "Note your mood at noon and evening in one line", "Find the top trigger of bad moods and plan a fix", "Steady Sailor"),
 "Compassion": ("💗", "Ask one person how they really are, then listen", "Do one unexpected kind act", "Kind Heart"),
 "Helpfulness": ("🤝", "Offer help with one small task today", "Volunteer 1 hour for someone", "Helping Hand"),
 "Organisation": ("🗂️", "Tidy one space for 10 minutes and plan tomorrow", "Do a Sunday plan: tasks, times, places", "Order Master"),
 "Diligence": ("⏱️", "Finish the hardest task first for 25 focused minutes", "Check every piece of work once before sending", "Finisher"),
 "Imagination": ("🎨", "Write or sketch 3 new ideas for any problem", "Try one creative hobby for 30 minutes", "Idea Machine"),
 "Intellect": ("📚", "Learn one new word or concept and explain it simply", "Read or watch one deep long-form piece", "Big Brain")}

_C = """Software Engineer|20,50,0,60,70
Data Scientist|10,50,0,65,80
Doctor / Physician|40,65,65,75,55
Nurse|50,60,80,70,30
Teacher|60,55,70,60,60
School Principal|70,65,65,75,50
Psychologist|45,60,80,55,70
Counsellor / Therapist|50,60,85,50,60
Social Worker|55,60,85,55,45
Lawyer|60,55,30,75,65
Judge|40,70,45,80,60
Accountant / Auditor|20,55,30,85,35
Financial Analyst|30,55,20,75,55
Banker|55,60,40,75,35
Entrepreneur|75,65,30,65,80
Project Manager|65,65,60,85,45
HR Manager|70,60,75,70,45
Marketing Manager|70,50,55,60,75
Sales Executive|85,65,50,60,40
Journalist|65,50,35,55,80
Writer / Author|20,40,35,60,90
Graphic Designer|35,45,45,60,90
Architect|35,55,45,70,85
Civil Engineer|30,60,40,80,50
Mechanical Engineer|25,55,35,75,60
Electrician / Technician|25,55,45,75,30
Pilot|40,80,40,85,40
Police / Security Officer|55,75,40,75,30
Military Officer|60,80,45,85,40
Chef|55,50,45,65,75
Hotel / Hospitality Manager|75,60,75,70,40
Customer Support Lead|65,70,80,65,35
Event Planner|80,55,65,80,60
Public Relations Specialist|80,55,60,65,65
Politician / Diplomat|80,65,55,65,70
Researcher / Scientist|15,55,35,70,90
University Professor|45,50,55,65,85
Librarian / Archivist|10,55,60,80,55
Musician / Performer|70,35,50,45,90
Photographer / Filmmaker|45,45,50,55,90
UX / Product Designer|45,55,65,65,80
Cybersecurity Analyst|15,60,25,80,70
Pharmacist|30,60,60,85,45
Physiotherapist|55,60,75,70,40
Fitness Coach|80,60,70,65,40
Environmental Scientist|25,55,55,65,80
Urban Planner|45,55,55,70,75
Management Consultant|70,60,45,75,75
Operations Manager|60,70,50,85,40
Real Estate Agent|80,60,55,55,45"""
CAREERS = {l.split("|")[0]: [int(x) for x in l.split("|")[1].split(",")] for l in _C.splitlines()}


def to_likert(v):
    """0-100 slider -> 1-5 Likert (0=Disagree, 50=Neutral, 100=Agree)"""
    return 1 + float(v) / 100 * 4


def scores_from_matrix(X):
    """X: n x 50 Likert (1-5), columns ordered EXT1..10, EST1..10, AGR.., CSN.., OPN..  ->  n x 5 scores (0-100)"""
    X = np.asarray(X, dtype=float).copy()
    out = np.zeros((len(X), 5))
    for j, t in enumerate(TRAITS):
        blk = X[:, j * 10:(j + 1) * 10]
        for n in NEG[t]:
            blk[:, n - 1] = 6 - blk[:, n - 1]
        s = (blk.mean(axis=1) - 1) / 4 * 100
        out[:, j] = 100 - s if t == "EST" else s
    return out


def vector_from_answers(ans):
    """ans: {item_id: slider 0-100} -> 50 Likert values"""
    return np.array([to_likert(ans[q["id"]]) for t in TRAITS for q in QUESTIONS[t]])


def trait_scores(vec):
    s = scores_from_matrix(vec.reshape(1, -1))[0]
    return {t: float(v) for t, v in zip(TRAITS, s)}


def facet_scores(vec):
    out = {}
    for name, (t, items) in FACETS.items():
        base = TRAITS.index(t) * 10
        vals = [(6 - vec[base + n - 1]) if n in NEG[t] else vec[base + n - 1] for n in items]
        s = (np.mean(vals) - 1) / 4 * 100
        out[name] = float(100 - s if t == "EST" else s)
    return out


def level(score):
    if score >= 80: return "Elite", "b-elite", "#52b788"
    if score >= 60: return "Average", "b-avg", "#d9a441"
    return "Needs Improvement", "b-low", "#d2555c"


def load_norms():
    p = os.path.join(HERE, "insight360_norms.json")
    return json.load(open(p)) if os.path.exists(p) else None


def percentile(norms, trait, score):
    return float(np.interp(score, norms["pct"][trait], np.arange(101)))


def archetype(norms, scores):
    """nearest centroid; confidence = softmax-style share of the closest archetype (fallback when classifier is absent)"""
    c = np.array(norms["centroids"]); x = np.array([scores[t] for t in TRAITS])
    d = np.linalg.norm(c - x, axis=1); w = np.exp(-d / 12); p = w / w.sum()
    i = int(np.argmin(d))
    return i, float(p[i]), p


def describe(norms, idx):
    a = norms["archetypes"][idx]
    return a["name"], a["tagline"], a["strength"], a["watch"]


def top_careers(scores, k=3):
    res = []
    for c, req in CAREERS.items():
        need = {t: q for t, q in zip(TRAITS, req) if q > 0}
        gaps = [max(0, q - scores[t]) + 0.25 * max(0, scores[t] - q) for t, q in need.items()]
        fit = float(np.clip(100 - np.mean(gaps), 0, 100))
        why = sorted(need, key=lambda t: -(scores[t] - need[t]))[:2]
        res.append((c, fit, [TNAME[t] for t in why]))
    res.sort(key=lambda x: -x[1])
    return {c: {"fit": f, "why": w} for c, f, w in res[:k]}


def quick_predict(norms, quick_ans):
    """10 slider answers (0-100) -> estimated 5 trait scores via ridge regression trained on the dataset"""
    q = norms["quick"]
    x = np.array([to_likert(quick_ans[i]) for i in q["items"]])
    return {t: float(np.clip(np.dot(q["coef"][j], x) + q["intercept"][j], 0, 100)) for j, t in enumerate(TRAITS)}


COUNTRY_NAMES = {"US": "United States", "GB": "United Kingdom", "CA": "Canada", "AU": "Australia", "DE": "Germany", "IN": "India", "PH": "Philippines",
    "MX": "Mexico", "NO": "Norway", "NL": "Netherlands", "SE": "Sweden", "MY": "Malaysia", "NZ": "New Zealand", "ID": "Indonesia", "SG": "Singapore",
    "BR": "Brazil", "FR": "France", "IT": "Italy", "ES": "Spain", "PL": "Poland", "IE": "Ireland", "FI": "Finland", "DK": "Denmark", "RO": "Romania",
    "CO": "Colombia", "RU": "Russia", "BE": "Belgium", "AR": "Argentina", "ZA": "South Africa", "HK": "Hong Kong", "TR": "Turkey", "PK": "Pakistan",
    "PT": "Portugal", "GR": "Greece", "CH": "Switzerland", "AT": "Austria", "AE": "United Arab Emirates", "CL": "Chile", "HR": "Croatia"}


def cname(code):
    """ISO country code from the dataset -> 'United Kingdom (GB)'"""
    return f"{COUNTRY_NAMES.get(code, code)} ({code})"


def original_table(ans):
    """Every dataset variable with the person's answer on the slider (0-100) and on the ORIGINAL 1-5 scale"""
    return [{"Variable": q["id"], "Trait": TNAME[t], "Statement": q["text"], "Slider (0-100)": int(ans[q["id"]]),
             "Original value (1-5)": round(to_likert(ans[q["id"]]), 2)} for t in TRAITS for q in QUESTIONS[t]]


def original_trait_means(vec):
    """Trait codes on the original 1-5 scale (after reverse-keying; EST is the dataset's own neuroticism-keyed scale)"""
    out = {}
    for j, t in enumerate(TRAITS):
        blk = vec[j * 10:(j + 1) * 10].copy()
        for n in NEG[t]: blk[n - 1] = 6 - blk[n - 1]
        out[t] = float(blk.mean())
    return out
