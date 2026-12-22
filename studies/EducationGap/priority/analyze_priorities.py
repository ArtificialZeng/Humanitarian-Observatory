#!/usr/bin/env python3
"""Offline analysis for priorities: 4-vs-12 sector ratios and Education leave-one-out."""

import pandas as pd

SECTORS_FILE = "sectors.csv"
EDU_FILE = "education.csv"


def main():
    sec = pd.read_csv(SECTORS_FILE)
    edu = pd.read_csv(EDU_FILE)

    print("=== SECTORS FILTER (a_count==4 & b_count==12) ===")
    excl = sec[~((sec["a_count"] == 4) & (sec["b_count"] == 12))]
    if len(excl):
        print("Excluded sectors (not 4 and 12):", excl[["name", "a_count", "b_count"]].to_dict(orient="records"))

    s = sec[(sec["a_count"] == 4) & (sec["b_count"] == 12)].copy()

    # Compute all three pooled ratios for group A and group B, and diff = A - B
    s["a_tgt_need"] = s["a_target"] / s["a_need"]
    s["b_tgt_need"] = s["b_target"] / s["b_need"]
    s["diff_tgt_need"] = s["a_tgt_need"] - s["b_tgt_need"]

    s["a_pri_need"] = s["a_prioritized"] / s["a_need"]
    s["b_pri_need"] = s["b_prioritized"] / s["b_need"]
    s["diff_pri_need"] = s["a_pri_need"] - s["b_pri_need"]

    s["a_pri_tgt"] = s["a_prioritized"] / s["a_target"]
    s["b_pri_tgt"] = s["b_prioritized"] / s["b_target"]
    s["diff_pri_tgt"] = s["a_pri_tgt"] - s["b_pri_tgt"]

    # Rankings of diff (1 = lowest/most negative A - B)
    s["rk_diff_tgt_need"] = s["diff_tgt_need"].rank(method="min").astype(int)
    s["rk_diff_pri_need"] = s["diff_pri_need"].rank(method="min").astype(int)
    s["rk_diff_pri_tgt"] = s["diff_pri_tgt"].rank(method="min").astype(int)

    s.to_csv("priorities_sectors_summary.csv", index=False)

    for label, ac, bc, dc, rc in [
        ("prioritized/need (优先目标/需求)", "a_pri_need", "b_pri_need", "diff_pri_need", "rk_diff_pri_need"),
        ("targeted/need (目标/需求)", "a_tgt_need", "b_tgt_need", "diff_tgt_need", "rk_diff_tgt_need"),
        ("prioritized/targeted (优先目标/目标)", "a_pri_tgt", "b_pri_tgt", "diff_pri_tgt", "rk_diff_pri_tgt"),
    ]:
        print(f"\n=== {label} (sorted by A - B ascending) ===")
        out = s.sort_values(dc)[["name", ac, bc, dc, rc]].copy()
        for c in [ac, bc, dc]:
            out[c] = (out[c] * 100.0).round(2)
        print(out.to_string(index=False))

    # Reconcile education.csv against Education row in sectors.csv
    e_valid = edu[
        (edu["type"] == "HNRP")
        & edu["rank"].notna()
        & edu["need"].notna()
        & edu["targeted"].notna()
        & edu["prioritized"].notna()
    ].copy()
    e_a = e_valid[e_valid["rank"] <= 4].copy()
    e_b = e_valid[e_valid["rank"] > 4].copy()
    print(f"\n=== EDUCATION RECONCILIATION (HNRP valid: A={len(e_a)}, B={len(e_b)}) ===")
    edu_sec = s[s["name"] == "Education"].iloc[0]
    for grp, df_g, pref in [("A", e_a, "a"), ("B", e_b, "b")]:
        dn = int(df_g["need"].sum() - edu_sec[f"{pref}_need"])
        dt = int(df_g["targeted"].sum() - edu_sec[f"{pref}_target"])
        dp = int(df_g["prioritized"].sum() - edu_sec[f"{pref}_prioritized"])
        print(f"  Group {grp}: n={len(df_g)}, Δneed={dn}, Δtarget={dt}, Δprioritized={dp}")

    # Baseline Education diffs
    base_pri_need = e_a["prioritized"].sum() / e_a["need"].sum() - e_b["prioritized"].sum() / e_b["need"].sum()
    base_tgt_need = e_a["targeted"].sum() / e_a["need"].sum() - e_b["targeted"].sum() / e_b["need"].sum()
    base_pri_tgt = e_a["prioritized"].sum() / e_a["target" if "target" in e_a else "targeted"].sum() - e_b["prioritized"].sum() / e_b["targeted"].sum()

    # Equal-weight baseline
    for df_g in (e_a, e_b):
        df_g["r_pri_need"] = df_g["prioritized"] / df_g["need"]
        df_g["r_tgt_need"] = df_g["targeted"] / df_g["need"]
        df_g["r_pri_tgt"] = df_g["prioritized"] / df_g["targeted"]

    base_eq_pri_need = e_a["r_pri_need"].mean() - e_b["r_pri_need"].mean()
    base_eq_tgt_need = e_a["r_tgt_need"].mean() - e_b["r_tgt_need"].mean()
    base_eq_pri_tgt = e_a["r_pri_tgt"].mean() - e_b["r_pri_tgt"].mean()

    print("\nEducation baseline (A - B, percentage points):")
    print(f"  Pooled: pri/need={base_pri_need*100:+.2f} pp | tgt/need={base_tgt_need*100:+.2f} pp | pri/tgt={base_pri_tgt*100:+.2f} pp")
    print(f"  Equal : pri/need={base_eq_pri_need*100:+.2f} pp | tgt/need={base_eq_tgt_need*100:+.2f} pp | pri/tgt={base_eq_pri_tgt*100:+.2f} pp")

    # Leave-one-out across all 16 valid Education HNRP plans
    loo_rows = []
    other_sec = s[s["name"] != "Education"]
    for _, r in pd.concat([e_a.assign(grp="A"), e_b.assign(grp="B")]).iterrows():
        plan = r["plan"]
        grp = r["grp"]
        ga = e_a[e_a["plan"] != plan] if grp == "A" else e_a
        gb = e_b[e_b["plan"] != plan] if grp == "B" else e_b

        d_pn = ga["prioritized"].sum() / ga["need"].sum() - gb["prioritized"].sum() / gb["need"].sum()
        d_tn = ga["targeted"].sum() / ga["need"].sum() - gb["targeted"].sum() / gb["need"].sum()
        d_pt = ga["prioritized"].sum() / ga["targeted"].sum() - gb["prioritized"].sum() / gb["targeted"].sum()

        eq_pn = ga["r_pri_need"].mean() - gb["r_pri_need"].mean()
        eq_tn = ga["r_tgt_need"].mean() - gb["r_tgt_need"].mean()
        eq_pt = ga["r_pri_tgt"].mean() - gb["r_pri_tgt"].mean()

        rk_pn = int((other_sec["diff_pri_need"] < d_pn).sum()) + 1
        rk_tn = int((other_sec["diff_tgt_need"] < d_tn).sum()) + 1
        rk_pt = int((other_sec["diff_pri_tgt"] < d_pt).sum()) + 1

        loo_rows.append({
            "dropped_plan": plan,
            "group": grp,
            "diff_pri_need_pp": round(d_pn * 100, 3),
            "flip_pri_need": (d_pn * base_pri_need) < 0,
            "rk_pri_need": rk_pn,
            "diff_tgt_need_pp": round(d_tn * 100, 3),
            "flip_tgt_need": (d_tn * base_tgt_need) < 0,
            "rk_tgt_need": rk_tn,
            "diff_pri_tgt_pp": round(d_pt * 100, 3),
            "flip_pri_tgt": (d_pt * base_pri_tgt) < 0,
            "rk_pri_tgt": rk_pt,
            "eq_pri_need_pp": round(eq_pn * 100, 3),
            "eq_tgt_need_pp": round(eq_tn * 100, 3),
            "eq_pri_tgt_pp": round(eq_pt * 100, 3),
            "eq_flip_pri_tgt": (eq_pt * base_eq_pri_tgt) < 0,
        })

    loo_df = pd.DataFrame(loo_rows)
    loo_df.to_csv("priorities_education_loo.csv", index=False)

    print("\n=== EDUCATION LEAVE-ONE-OUT SUMMARY (16 plans) ===")
    print(f"  Sign flips (pooled): pri/need={int(loo_df['flip_pri_need'].sum())}, tgt/need={int(loo_df['flip_tgt_need'].sum())}, pri/tgt={int(loo_df['flip_pri_tgt'].sum())}")
    print(f"  Sign flips (equal ): pri/tgt={int(loo_df['eq_flip_pri_tgt'].sum())}")
    print(f"  Range (pooled pp):")
    for col in ["diff_pri_need_pp", "diff_tgt_need_pp", "diff_pri_tgt_pp"]:
        mn = loo_df.loc[loo_df[col].idxmin()]
        mx = loo_df.loc[loo_df[col].idxmax()]
        print(f"    {col:18s}: [{mn[col]:+.2f} ({mn['dropped_plan']}), {mx[col]:+.2f} ({mx['dropped_plan']})]")
    print("\nFull LOO table:")
    print(loo_df[["dropped_plan", "group", "diff_pri_need_pp", "diff_tgt_need_pp", "diff_pri_tgt_pp", "flip_pri_tgt", "rk_pri_need", "rk_tgt_need", "rk_pri_tgt"]].to_string(index=False))


if __name__ == "__main__":
    main()
