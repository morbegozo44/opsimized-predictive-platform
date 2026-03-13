import pandas as pd
from utils.validation import validate_mapping

def test_validate_mapping_missing_column():
    df = pd.DataFrame({"A":[1]})
    mapping = {"origin_city":"ORIG"}
    errors = validate_mapping(df, mapping)
    assert len(errors) == 1
