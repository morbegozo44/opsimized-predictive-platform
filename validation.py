import pandas as pd

def validate_mapping(df: pd.DataFrame, mapping: dict) -> list:
    errors = []
    for std_field, col in mapping.items():
        if col and col not in df.columns:
            errors.append(f"Mapped column not found: {std_field} -> {col}")
    return errors
