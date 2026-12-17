"""Parquet without pyarrow (Thu Dec 17): the workspace was rebuilt in a container without pyarrow or fastparquet, and packages
are not installed here. When neither engine imports, DataFrame.to_parquet / pd.read_parquet keep their file names but store
pickles, so the Bolder scripts run unchanged. If an engine is present, nothing is patched; then rerun ladder/prep.py once, since
files written by the fallback are pickles and an engine cannot read them."""
import pandas as pd
try:
    import pyarrow  # noqa: F401
    ENGINE = 'pyarrow'
except ImportError:
    try:
        import fastparquet  # noqa: F401
        ENGINE = 'fastparquet'
    except ImportError:
        ENGINE = None
if ENGINE is None and not getattr(pd, '_wedge_pq_shim', False):
    def _to_parquet(self, path, *a, **k):
        self.to_pickle(path)
    def _read_parquet(path, *a, columns=None, **k):
        df = pd.read_pickle(path)
        return df[list(columns)] if columns is not None else df
    pd.DataFrame.to_parquet = _to_parquet
    pd.read_parquet = _read_parquet
    pd._wedge_pq_shim = True
