import pandas as pd
from src.mc1_data import resolve
from src.mc1_demo import prepare
from src.w3_context import context_rows,figure


def test_context_nulls_lists_and_origins():
    original,t,_,_=prepare()
    rows=context_rows(t,{})
    for row in rows.itertuples():
        value=resolve(original,row.item_pointer)
        if row.state=="ausente":
            assert value is None and pd.isna(row.number)
        elif row.state=="lista vazia":
            assert value==[] and row.n==0
        else:
            assert value==row.raw
    assert len(rows[rows.field=="stock_price"])==len(t["rounds"])
    assert len(figure(rows).to_dict(validate=True)["vconcat"])==4
