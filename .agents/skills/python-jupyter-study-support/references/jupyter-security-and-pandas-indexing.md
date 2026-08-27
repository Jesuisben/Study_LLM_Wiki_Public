# Jupyter Security and pandas Indexing

## Windows Launcher Pattern

If `Scripts/jupyter.exe`, `jupyter-notebook.exe`, or `jupyter-lab.exe` is blocked, verify the executable path and signature before concluding malware. pip-generated wrappers may be unsigned while the Python executable is validly signed.

Safer launch forms:

```shell
python -m notebook
python -m jupyterlab
py -3.11 -m notebook
py -3.11 -m jupyterlab
```

If a package binary was quarantined, prefer reinstalling from an official package source over immediate restore. Keep Defender real-time protection enabled and explain any Smart App Control tradeoff.

## `loc` and `iloc`

```python
df.loc["row_a":"row_c"]
df.loc[:, "col_a":"col_c"]
df.iloc[1]
df.iloc[:, 1:3]
```

- `loc` uses labels and label slices are normally inclusive.
- `iloc` uses zero-based integer positions and standard Python half-open slices.
- `df.loc["col_a"]` asks for a row label named `col_a`; it is not a column selection.
- `df["col_a"]` selects a column by the common bracket shortcut.

Boolean filtering:

```python
df.loc[df["score"] >= 80]
df.loc[lambda current: current["score"] >= 80]
```

The lambda receives the current DataFrame and returns a Boolean Series.
