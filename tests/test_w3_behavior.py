import pandas as pd
import pytest

from src.w3_behavior import composition, model_cell
from src.w3_query import frames
from src.mc1_demo import prepare


def test_models_and_incomplete_coverage():
    original,tables,relations,legacy=prepare()
    data=frames(tables,relations)
    df=data["messages"]
    row=model_cell(data,legacy["records"][0]["source_sha256"],"channel","side_huddle","B")["result"]
    b=df[df.window.eq("B")]
    a=df[df.window.eq("A")]
    n=len(b)
    assert row["E_ind"]==pytest.approx(n*df.channel.eq("side_huddle").mean())
    assert row["E_A"]==pytest.approx(n*a.channel.eq("side_huddle").mean())
    manual=sum(a[a.agent_id==agent].channel.eq("side_huddle").mean() for agent in b.agent_id)
    assert row["E_adjusted"]==pytest.approx(manual)
    assert row["r_ind"]==pytest.approx((row["O"]-row["E_ind"])/row["E_ind"]**.5)
    missing=composition(df,"channel","side_huddle","B",a[a.agent_id!=b.agent_id.iloc[0]])
    assert missing["E_adjusted"] is None and missing["N_covered"]<len(b)
