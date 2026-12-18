"""Re-train Insight360 on the Big Five dataset:  python train_model.py data-final.csv"""
import sys, json, time
import numpy as np, pandas as pd, joblib
from sklearn.cluster import MiniBatchKMeans
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import Ridge
from sklearn.metrics import accuracy_score, r2_score
import engine as E

t0 = time.time()
ITEMS = [f"{t}{i}" for t in E.TRAITS for i in range(1, 11)]
df = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else "data-final.csv", sep="\t",
                 usecols=ITEMS + ["country", "IPC", "testelapse"], dtype={c: "float32" for c in ITEMS})
n0 = len(df)
df = df.dropna(subset=ITEMS)
ok = (df[ITEMS].min(axis=1) >= 1) & (df[ITEMS].max(axis=1) <= 5) & (df.IPC == 1) & df.testelapse.between(60, 3600)
df = df[ok].reset_index(drop=True)
print(f"rows: {n0:,} -> {len(df):,} clean (valid answers, IPC==1, 1-60 min)")
X = df[ITEMS].to_numpy(); S = E.scores_from_matrix(X)
rng = np.random.default_rng(42); N = {"rows_raw": n0, "rows_clean": len(df)}

# --- norms
N["pct"] = {t: np.percentile(S[:, j], np.arange(101)).round(2).tolist() for j, t in enumerate(E.TRAITS)}
N["mean"] = S.mean(0).round(2).tolist(); N["std"] = S.std(0).round(2).tolist()
N["hist"] = {t: np.histogram(S[:, j], bins=20, range=(0, 100))[0].tolist() for j, t in enumerate(E.TRAITS)}
N["corr"] = np.corrcoef(S.T).round(3).tolist()
N["time_pct"] = np.percentile(df.testelapse, np.arange(101)).round(1).tolist()
tm = pd.DataFrame(S, columns=E.TRAITS); tm["t"] = df.testelapse.clip(upper=1800)
tm["bin"] = pd.qcut(tm.t, 5, labels=False)
N["by_speed"] = tm.groupby("bin")[E.TRAITS].mean().round(2).values.tolist()
N["speed_edges"] = np.percentile(tm.t, [0, 20, 40, 60, 80, 100]).round(0).tolist()
cc = df.assign(**{t: S[:, j] for j, t in enumerate(E.TRAITS)})
cc = cc[~cc.country.isin(["NONE", None]) & cc.country.notna()]
g = cc.groupby("country")[E.TRAITS].agg(["mean", "count"])
cn = {}
for c in g.index:
    n = int(g.loc[c, (E.TRAITS[0], "count")])
    if n >= 1500: cn[c] = {"n": n, "mean": [round(float(g.loc[c, (t, "mean")]), 1) for t in E.TRAITS]}
N["countries"] = dict(sorted(cn.items(), key=lambda kv: -kv[1]["n"])[:60])

# --- archetypes (unsupervised K-Means on the 5 trait scores)
K = 8
km = MiniBatchKMeans(K, n_init=5, random_state=42, batch_size=8192).fit(S[rng.choice(len(S), 200000, replace=False)])
lab = km.predict(S); C = km.cluster_centers_
z = (C - S.mean(0)) / S.std(0); names, used = [], set()
for k in range(K):
    o = np.argsort(-np.abs(z[k])); t1, t2 = o[0], o[1]
    nm = f"The {E.ADJ[E.TRAITS[t2]][int(z[k][t2] < 0)]} {E.NOUN[E.TRAITS[t1]][int(z[k][t1] < 0)]}"
    if nm in used:
        t3 = o[2]; nm = f"The {E.ADJ[E.TRAITS[t3]][int(z[k][t3] < 0)]} {E.NOUN[E.TRAITS[t1]][int(z[k][t1] < 0)]}"
    used.add(nm); names.append((nm, o))
N["centroids"] = C.round(2).tolist(); N["archetypes"] = []
for k, (nm, o) in enumerate(names):
    t1, tl = E.TRAITS[o[0]], E.TRAITS[int(np.argmin(z[k]))]
    hi = z[k][o[0]] > 0; lo_t = E.TRAITS[int(np.argmin(z[k]))]; lo = z[k].min() < 0
    N["archetypes"].append({"name": nm, "share": round(float((lab == k).mean() * 100), 1),
        "tagline": f"{E.TNAME[t1]} {'high' if hi else 'low'} defines how you show up",
        "strength": E.STRENGTH[(t1, int(hi))], "watch": E.WATCH[(lo_t, int(not lo))]})

# --- supervised models
idx = rng.permutation(len(X)); tr, te = idx[:150000], idx[150000:200000]
clf = HistGradientBoostingClassifier(max_iter=120, random_state=42).fit(X[tr], lab[tr])
N["clf_acc"] = round(float(accuracy_score(lab[te], clf.predict(X[te]))), 4)
N["avg_conf"] = round(float(clf.predict_proba(X[te]).max(axis=1).mean() * 100), 1)
qi = [ITEMS.index(i) for i in E.QUICK_ITEMS]; Xq = X[:, qi]
rg = Ridge(1.0).fit(Xq[tr], S[tr]); P = rg.predict(Xq[te])
N["quick"] = {"items": E.QUICK_ITEMS, "coef": rg.coef_.round(4).tolist(), "intercept": rg.intercept_.round(3).tolist(),
              "r2": [round(float(r2_score(S[te][:, j], P[:, j])), 3) for j in range(5)]}
imp = np.abs(rg.coef_).sum(0); N["quick"]["weight"] = (imp / imp.sum()).round(3).tolist()
json.dump(N, open("insight360_norms.json", "w"))
joblib.dump(clf, "insight360_model.joblib", compress=3)
print("archetypes:", [(a["name"], a["share"]) for a in N["archetypes"]])
print("classifier acc", N["clf_acc"], "| quick-10 R2", N["quick"]["r2"], f"| {time.time()-t0:.0f}s")
