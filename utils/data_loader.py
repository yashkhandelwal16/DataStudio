import os
import io
from typing import Optional, Union
import pandas as pd

def load_dataset(file_path: Optional[str] = None, file_content: Optional[bytes] = None, filename: Optional[str] = None) -> pd.DataFrame:
    """
    Load a dataset from CSV, Excel, or JSON into a pandas DataFrame.
    Can load from a physical file path OR from raw bytes.
    """
    if file_content is not None:
        if not filename:
            raise ValueError("filename must be provided when loading from bytes.")
        _, ext = os.path.splitext(filename)
        input_data = io.BytesIO(file_content)
    elif file_path is not None:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        _, ext = os.path.splitext(file_path)
        input_data = file_path
    else:
        raise ValueError("Either file_path or file_content must be provided.")

    ext = ext.lower()

    if ext == ".csv":
        # Use 'c' engine for speed. Try UTF-8 first (with BOM support), then
        # fall back to Latin-1 so common Excel exports do not fail outright.
        def _read_csv(source):
            return pd.read_csv(
                source, engine="c", low_memory=False, encoding="utf-8-sig"
            )

        try:
            df = _read_csv(input_data)
        except UnicodeDecodeError:
            if hasattr(input_data, "seek"):
                input_data.seek(0)
            df = pd.read_csv(
                input_data, engine="c", low_memory=False, encoding="latin-1"
            )
    elif ext in (".xlsx", ".xls"):
        try:
            if ext == ".xlsx":
                df = pd.read_excel(input_data, engine='openpyxl')
            else:
                df = pd.read_excel(input_data, engine='xlrd')
        except ImportError as import_err:
            raise ImportError(
                "Missing required Excel dependency. Install xlrd>=2.0.1 for .xls support and openpyxl for .xlsx support. "
                "Use pip install xlrd>=2.0.1 openpyxl"
            ) from import_err
    elif ext == ".json":
        try:
            df = pd.read_json(input_data)
        except ValueError as json_err:
            raise ValueError(f"Could not parse JSON dataset: {json_err}") from json_err
    else:
        raise ValueError(f"Unsupported file type: {ext}")

    if df.empty:
        raise ValueError("The uploaded file appears to be empty.")

    return df

