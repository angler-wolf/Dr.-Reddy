import pandas as pd
import matplotlib.pyplot as plt

file = "/Users/gunitsrivastav/Downloads/reactions.xlsx"
sheets = ["Table 1", "Table 2", "Table 3"]

reaction_data = {}

for i, sheet in enumerate(sheets, start=1):
    df = pd.read_excel(file, sheet_name=sheet, skiprows=2, header=0)
    df.columns = ["Temp", "Conc0", "Time", "A", "B", "I"]

    
    df = df.dropna()
    for col in ["Temp", "Conc0", "Time", "A", "B", "I"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna()

    reaction_data[f"Reaction {i}"] = df
    print(f"Loaded {sheet}: {len(df)} rows")


temps_common = sorted(set.intersection(*(set(df["Temp"].unique()) for df in reaction_data.values())))
conc_common = sorted(set.intersection(*(set(df["Conc0"].unique()) for df in reaction_data.values())))
time_common = sorted(set.intersection(*(set(df["Time"].unique()) for df in reaction_data.values())))

print("\nCommon Conditions Across All Reactions:")
print("Temperatures:", temps_common)
print("Initial Concentrations:", conc_common)
print("Common time points:", time_common)
print("👉 Number of common time points:", len(time_common))


t_low = temps_common[0]
t_high = temps_common[-1]
t_mid = temps_common[len(temps_common)//2]

print(f"\nSelected representative Temperatures: Low={t_low}, Mid={t_mid}, High={t_high}")


for conc_sel in conc_common:
    fig, axes = plt.subplots(1, 3, figsize=(18, 5), sharey=True)
    for j, T_sel in enumerate([t_low, t_mid, t_high]):
        ax = axes[j]
        for rxn, df in reaction_data.items():
            subset = df[(df["Temp"] == T_sel) &
                        (df["Conc0"] == conc_sel)]
            if not subset.empty:
                ax.plot(subset["Time"], subset["B"], label=rxn, marker="o")
        ax.set_title(f"Temp={T_sel}°C, Conc0={conc_sel}")
        ax.set_xlabel("Time (h)")
        ax.set_ylabel("B (mg/ml)")
        ax.grid(True)
    axes[-1].legend(bbox_to_anchor=(1.05, 1), loc="upper left")
    plt.suptitle(f"Reaction Comparison at Representative Temperatures", fontsize=16)
    plt.tight_layout(rect=[0, 0, 0.85, 0.95])
    plt.show()


print("\n=== Conversion, Yield, Selectivity at Representative Temps ===")

results = []

for rxn, df in reaction_data.items():
    for T_sel in [t_low, t_mid, t_high]:
        for conc_sel in conc_common:
            subset = df[(df["Temp"] == T_sel) & (df["Conc0"] == conc_sel)]
            if subset.empty:
                continue

            C_A0 = conc_sel
            
            last_row = subset.loc[subset["Time"].idxmax()]

            C_A = last_row["A"]
            C_B = last_row["B"]

            conv = (C_A0 - C_A) / C_A0 * 100
            yield_b = C_B / C_A0 * 100
            select = yield_b / conv if conv > 0 else 0

            results.append({
                "Reaction": rxn,
                "Temp (°C)": T_sel,
                "Conc0": conc_sel,
                "Time (h)": last_row["Time"],
                "Conversion (%)": round(conv, 2),
                "Yield (%)": round(yield_b, 2),
                "Selectivity": round(select, 3)
            })

results_df = pd.DataFrame(results)
print(results_df)
