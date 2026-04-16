"""
Sample metadata for 37.xlsx, 55.xlsx, 73.xlsx
Use this to group columns by DAA and Layer for analysis.
"""
import pandas as pd

# Column -> (DAA, Layer, Replicate)
SAMPLE_INFO = {
    "AW1-1": ("15 DAA", "AL", 1), "AW1-2": ("15 DAA", "AL", 2), "AW1-3": ("15 DAA", "AL", 3),
    "AW2-1": ("15 DAA", "SA", 1), "AW2-2": ("15 DAA", "SA", 2), "AW2-3": ("15 DAA", "SA", 3),
    "AW3-1": ("15 DAA", "SE", 1), "AW3-2": ("15 DAA", "SE", 2), "AW3-3": ("15 DAA", "SE", 3),
    "AW4-1": ("15 DAA", "ETCS", 1), "AW4-2": ("15 DAA", "ETCS", 2), "AW4-3": ("15 DAA", "ETCS", 3),
    "AG1-1": ("26 DAA", "AL", 1), "AG1-2": ("26 DAA", "AL", 2), "AG1-3": ("26 DAA", "AL", 3),
    "AG2-1": ("26 DAA", "SA", 1), "AG2-2": ("26 DAA", "SA", 2), "AG2-3": ("26 DAA", "SA", 3),
    "AG3-1": ("26 DAA", "SE", 1), "AG3-2": ("26 DAA", "SE", 2), "AG3-3": ("26 DAA", "SE", 3),
    "AG4-1": ("26 DAA", "ETCS", 1), "AG4-2": ("26 DAA", "ETCS", 2), "AG4-3": ("26 DAA", "ETCS", 3),
}

# Layer order for plotting/sorting
LAYER_ORDER = ["AL", "SA", "SE", "ETCS"]
DAA_ORDER = ["15 DAA", "26 DAA"]


def get_metadata_df():
    """DataFrame with columns: sample_id, DAA, Layer, Replicate."""
    rows = [(col, *SAMPLE_INFO[col]) for col in SAMPLE_INFO]
    return pd.DataFrame(rows, columns=["sample_id", "DAA", "Layer", "Replicate"])


def columns_for(DAA=None, Layer=None):
    """Return list of column names for given DAA and/or Layer (None = all)."""
    out = []
    for col, (d, l, _) in SAMPLE_INFO.items():
        if DAA is not None and d != DAA:
            continue
        if Layer is not None and l != Layer:
            continue
        out.append(col)
    return out


def mean_by_DAA_Layer(df, value_columns=None):
    """
    For a gene-by-sample DataFrame, compute mean per (DAA, Layer).
    value_columns: list of sample columns; if None, uses SAMPLE_INFO keys.
    Returns DataFrame with index = gene (or original index), columns = (DAA, Layer) e.g. ('15 DAA','AL').
    """
    if value_columns is None:
        value_columns = list(SAMPLE_INFO.keys())
    meta = get_metadata_df()
    meta = meta.set_index("sample_id").loc[value_columns]
    result = pd.DataFrame(index=df.index)
    for (daa, layer), grp in meta.groupby(["DAA", "Layer"]):
        cols = grp.index.tolist()
        result[(daa, layer)] = df[cols].mean(axis=1)
    return result
