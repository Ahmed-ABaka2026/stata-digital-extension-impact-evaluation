"""Generate fully synthetic portfolio data and public-facing example outputs."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
TABLES = ROOT / "output" / "tables"
FIGURES = ROOT / "output" / "figures"
for p in (RAW, TABLES, FIGURES):
    p.mkdir(parents=True, exist_ok=True)

rng = np.random.default_rng(260827)
n1, n2 = 800, 1200
district_names = {1: "Riverbend", 2: "Greenfield", 3: "Laketown",
                  4: "Hillview", 5: "Eastgate", 6: "Westplain"}


def baseline(cohort, n):
    district = np.tile(np.arange(1, 7), int(np.ceil(n / 6)))[:n]
    rng.shuffle(district)
    local = np.arange(n)
    strata = (district - 1) * 10 + (local % 10) + 1
    treatment = np.zeros(n, dtype=np.int8)
    for s in np.unique(strata):
        idx = np.flatnonzero(strata == s)
        rng.shuffle(idx)
        treatment[idx[:len(idx)//2]] = 1
    gender = rng.choice([1, 2], n, p=[.82, .18]).astype(np.int8)
    phone = rng.choice([1, 2, 3], n, p=[.39, .28, .33]).astype(float)
    age = np.clip(np.rint(rng.normal(44, 10, n)), 20, 78).astype(np.int8)
    read = rng.binomial(1, .69 + .02 * treatment, n).astype(np.int8)
    income = np.round(rng.lognormal(np.log(65000), .70, n), -2)
    report_area = np.clip(rng.lognormal(np.log(.18), .55, n), .025, 1.8)
    gps_area = np.clip(report_area * rng.lognormal(0, .12, n), .02, 2.0)
    return pd.DataFrame({
        "farmer_id": [f"SYN{cohort}-{i+1:05d}" for i in range(n)],
        "cohort": np.full(n, cohort, dtype=np.int8), "treatment": treatment,
        "rand_strata": strata.astype(np.int16), "district_id": district.astype(np.int8),
        "district_name": pd.Series(district).map(district_names), "gender": gender,
        "age_years": age, "phone_type": phone, "can_read": read,
        "hh_income": income, "plot_area_reported": report_area,
        "plot_area_gps": gps_area
    })


b1 = baseline(1, n1)
b2 = baseline(2, n2)

cost_names = ["cost_seed", "cost_fertilizer", "cost_pesticide", "cost_labor",
              "cost_irrigation_rent", "cost_irrigation_purchase", "cost_tractor_rent",
              "cost_tractor_purchase", "cost_other"]
scales = [1800, 4200, 900, 6500, 800, 250, 3200, 180, 650]
for df in (b1, b2):
    for c, scale in zip(cost_names, scales):
        use = rng.binomial(1, .75 if c not in ["cost_irrigation_purchase", "cost_tractor_purchase"] else .08, len(df))
        val = np.round(rng.gamma(2.0, scale / 2.0, len(df)), -1) * use
        val = val.astype(float)
        val[use == 0] = np.nan
        df[c] = val
    df["rice_cost_total"] = df[cost_names].fillna(0).sum(axis=1)

# Intentional unknown code in raw cohort 2 phone type.
b2.loc[rng.choice(b2.index, 18, replace=False), "phone_type"] = 998
b2.to_stata(RAW / "baseline_cohort2_raw.dta", write_index=False, version=117)

b1_clean = b1.copy()
b1_clean["female"] = (b1_clean.gender == 2).astype(np.int8)
b1_clean["brick_phone"] = b1_clean.phone_type.isin([1, 2]).astype(np.int8)
b1_clean = b1_clean[["farmer_id", "cohort", "treatment", "rand_strata", "district_id",
                     "female", "age_years", "brick_phone", "can_read", "hh_income",
                     "rice_cost_total", "plot_area_reported", "plot_area_gps"]]
b1_clean.to_stata(RAW / "baseline_cohort1_clean.dta", write_index=False, version=117)

# Endline only for cohort 1, with simulated nonresponse and treatment effect.
respond = rng.binomial(1, .84, n1).astype(bool)
area_end = np.where(respond, b1.plot_area_reported * rng.lognormal(0, .08, n1), np.nan)
true_yield = 3900 + 850 * b1.treatment.astype(float) + rng.normal(0, 1050, n1)
true_yield = np.clip(true_yield, 350, None)
harvest = np.where(respond, true_yield * area_end * rng.lognormal(0, .09, n1), np.nan)
fert_use = np.where(respond, rng.binomial(1, .72 + .08 * b1.treatment.astype(float), n1), np.nan)
fert_type = np.full(n1, "", dtype=object)
users = np.flatnonzero(fert_use == 1)
fert_type[users] = rng.choice(["dap", "npk", "urea"], len(users), p=[.28, .49, .23])
endline = pd.DataFrame({"farmer_id": b1.farmer_id, "fertilizer_use": fert_use,
                        "fertilizer_type": fert_type, "plot_area_endline": area_end,
                        "harvest_kg": harvest})
endline.to_stata(RAW / "endline_cohort1_raw.dta", write_index=False, version=117)

allbase = pd.concat([b1, b2], ignore_index=True)
vi = 1.35 + .28 * allbase.treatment.astype(float) + .05 * (allbase.district_id.astype(float) - 3.5) + rng.normal(0, .25, len(allbase))
remote = pd.DataFrame({"farmer_id": allbase.farmer_id, "vegetation_index": vi})
remote.to_stata(RAW / "remote_sensing_fullsample.dta", write_index=False, version=117)

# Example public outputs independently computed from the synthetic data.
b2_clean = b2.copy()
b2_clean.loc[b2_clean.phone_type == 998, "phone_type"] = np.nan
b2_clean["female"] = np.where(b2_clean.gender.isna(), np.nan, b2_clean.gender.eq(2))
b2_clean["brick_phone"] = np.where(b2_clean.phone_type.isna(), np.nan, b2_clean.phone_type.isin([1, 2]))
basevars = list(b1_clean.columns)
base = pd.concat([b1_clean, b2_clean[basevars]], ignore_index=True)
e = endline.copy()
e["yield_reported"] = e.harvest_kg / e.plot_area_endline
full = base.merge(e, on="farmer_id", how="left").merge(remote, on="farmer_id", how="left")
full["yield_gps"] = full.harvest_kg / full.plot_area_gps

bal = []
for v in ["female", "age_years", "brick_phone", "can_read", "hh_income", "rice_cost_total"]:
    c = full.loc[full.treatment == 0, v].dropna(); t = full.loc[full.treatment == 1, v].dropna()
    bal.append([v, c.mean(), c.std(), len(c), t.mean(), t.std(), len(t), t.mean()-c.mean(),
                stats.ttest_ind(t, c, equal_var=False).pvalue])
pd.DataFrame(bal, columns=["variable", "control_mean", "control_sd", "control_N",
    "treatment_mean", "treatment_sd", "treatment_N", "difference", "p_value"]).to_csv(TABLES / "balance_table.csv", index=False)


def ols_hc1_fe(yvar):
    z = full[[yvar, "treatment", "rand_strata"]].dropna()
    fe = pd.get_dummies(z.rand_strata, drop_first=True, dtype=float)
    X = np.column_stack([np.ones(len(z)), z.treatment.to_numpy(float), fe.to_numpy()])
    y = z[yvar].to_numpy(float); inv = np.linalg.pinv(X.T @ X); beta = inv @ X.T @ y
    resid = y - X @ beta; n, k = X.shape
    vcov = (n/(n-k)) * inv @ (X.T @ (X * resid[:, None]**2)) @ inv
    se = np.sqrt(np.diag(vcov)); p = 2*stats.t.sf(abs(beta[1]/se[1]), n-k)
    r2 = 1-(resid@resid)/((y-y.mean())@(y-y.mean()))
    return beta[1], se[1], p, n, r2

rows = [[v, *ols_hc1_fe(v)] for v in ["yield_gps", "yield_reported", "vegetation_index"]]
pd.DataFrame(rows, columns=["outcome", "effect", "robust_se", "p_value", "N", "r_squared"]).to_csv(TABLES / "regression_table.csv", index=False)

y = full.yield_reported.dropna(); lo, hi = y.quantile([.01, .99])
fig, ax = plt.subplots(figsize=(7.2, 3.8), dpi=160)
for tr, label, color, ls in [(0, "Control", "#1E4E79", "-"), (1, "Treatment", "#B23A3A", "--")]:
    vals = full.loc[full.treatment == tr, "yield_reported"].dropna()
    vals = vals[(vals >= lo) & (vals <= hi)]
    grid = np.linspace(lo, hi, 350); kde = stats.gaussian_kde(vals)
    ax.plot(grid, kde(grid), label=label, color=color, ls=ls, lw=2.2)
ax.set(title="Synthetic endline rice-yield distribution", xlabel="Rice yield (kg/ha)", ylabel="Density")
ax.legend(frameon=False); ax.spines[["top", "right"]].set_visible(False); ax.grid(axis="y", alpha=.18)
fig.tight_layout(); fig.savefig(FIGURES / "yield_distribution.png", bbox_inches="tight"); plt.close(fig)

print("Synthetic portfolio data and example outputs created successfully.")
