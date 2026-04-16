import re
from pathlib import Path

import numpy as np
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt


def row_zscore(df: pd.DataFrame) -> pd.DataFrame:
    arr = df.to_numpy(dtype=float)
    mu = np.nanmean(arr, axis=1, keepdims=True)
    sd = np.nanstd(arr, axis=1, keepdims=True)
    sd[(~np.isfinite(sd)) | (sd == 0)] = 1.0
    z = (arr - mu) / sd
    z[~np.isfinite(z)] = 0.0
    return pd.DataFrame(z, index=df.index, columns=df.columns)


def main() -> None:
    base_dir = Path(r"c:\Users\user\OneDrive\Desktop\sp\colour map")
    infile = base_dir / "colurmap.xlsx"
    out_dir = Path(r"c:\Users\user\OneDrive\Desktop\sp\figures")
    out_dir.mkdir(parents=True, exist_ok=True)

    # Read first sheet
    raw = pd.read_excel(infile, sheet_name=0)

    # Amino acid labels are in second column
    labels = raw.iloc[:, 1].astype(str).str.strip()
    labels = labels.replace("", np.nan)

    # Keep AW/BW/CW columns only
    value_cols = [c for c in raw.columns if re.match(r"^(AW|BW|CW)\d+(\.\d+)?$", str(c))]
    values = raw[value_cols].apply(pd.to_numeric, errors="coerce")

    # Keep valid label rows
    keep = labels.notna()
    labels = labels[keep]
    values = values[keep]
    values.index = labels

    # Collapse replicates: AW1, AW1.1, AW1.2 -> AW1 (mean), etc.
    group_key = pd.Series(values.columns, index=values.columns).astype(str).str.replace(r"\.\d+$", "", regex=True)
    collapsed = values.T.groupby(group_key).mean().T

    # Ensure logical column order
    order = [f"{p}{i}" for p in ("AW", "BW", "CW") for i in range(1, 5)]
    existing = [c for c in order if c in collapsed.columns]
    collapsed = collapsed[existing]

    # Row z-score for contrast
    z = row_zscore(collapsed)

    # Plot
    plt.figure(figsize=(12, max(8, 0.22 * len(z))))
    ax = sns.heatmap(
        z,
        cmap="RdBu_r",
        vmin=-2,
        vmax=2,
        linewidths=0.2,
        linecolor="white",
        cbar_kws={"label": "Row z-score"},
    )
    ax.set_title("Color Map (AW/BW/CW collapsed replicates)")
    ax.set_xlabel("Groups")
    ax.set_ylabel("Amino acids")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()

    png_out = out_dir / "colormap_AW_BW_CW.png"
    pdf_out = out_dir / "colormap_AW_BW_CW.pdf"
    plt.savefig(png_out, dpi=300)
    plt.savefig(pdf_out)
    plt.close()

    # Export clean matrix too
    excel_out = out_dir / "colormap_AW_BW_CW_values.xlsx"
    with pd.ExcelWriter(excel_out, engine="openpyxl") as writer:
        collapsed.to_excel(writer, sheet_name="collapsed_values")
        z.to_excel(writer, sheet_name="row_zscore")

    print(f"Saved: {png_out}")
    print(f"Saved: {pdf_out}")
    print(f"Saved: {excel_out}")


if __name__ == "__main__":
    main()
