"""Tests for ai_value_flow.py — data invariants and Sankey shape.

Run: python test_ai_value_flow.py (pure tests, no network, no
Streamlit run).
"""

from ai_value_flow import (CAPACITY_GW, LAYERS, RENT_FLOWS,
                           multilayer_flows, multilayer_sankey,
                           multilayer_totals, rent_totals, validate)


def test_validate():
    assert validate() is True


def test_layers_top_to_bottom():
    assert len(LAYERS) == 6
    assert LAYERS[0]["layer"].startswith("1.")
    assert LAYERS[-1]["layer"].startswith("6.")
    for layer in LAYERS:
        assert layer["who"] and layer["collects"]
        assert layer["bottleneck"]


def test_rent_flows_are_disclosed_rates_only():
    # Every Sankey flow must carry terms + confidence; unweighted
    # relationships live in RELATIONSHIPS, never here.
    for flow in RENT_FLOWS:
        assert flow["bn_per_month"] > 0
        assert flow["label"] and flow["confidence"]
    by_landlord, by_tenant = rent_totals()
    # Anthropic's superseded $1.25bn rate must not be double-counted
    # alongside the ~$3.1bn full-delivery rate.
    assert by_tenant["Anthropic"] == 3.1
    assert abs(by_landlord["SpaceXAI"]
               - sum(f["bn_per_month"] for f in RENT_FLOWS)) < 1e-9


def test_capacity_now_not_above_peak():
    for _company, now, peak, _role in CAPACITY_GW:
        assert 0 < now <= peak


def test_multilayer_conservation():
    totals = multilayer_totals()
    assert len(totals) == 4
    sums = [sum(t.values()) for t in totals]
    # Every stage carries the same GW total: platform = hyperscaler
    # = chip+HBM providers = foundry.
    assert all(abs(s - sums[0]) < 1e-6 for s in sums), sums
    assert abs(sums[0] - 31.7) < 0.05
    # Landlord totals are the Epoch peak figures.
    assert abs(totals[1]["Oracle (OCI)"] - 5.94) < 1e-9
    assert abs(totals[1]["Meta (self-build)"] - 7.56) < 1e-9
    # Chip + HBM layer: Nvidia largest, HBM triopoly next.
    providers = totals[2]
    assert max(providers, key=providers.get) == "Nvidia"
    assert providers["SK hynix (HBM)"] > providers["Google TPU"]
    # Foundry: TSMC largest, Intel Foundry a rounding error.
    foundry = totals[3]
    assert max(foundry, key=foundry.get) == "TSMC"
    assert foundry["Intel Foundry"] < 0.1
    for _stage, _src, _tgt, gw, basis in multilayer_flows():
        assert gw > 0 and basis


def test_multilayer_sankey_shape():
    fig = multilayer_sankey()
    sankey = fig.data[0]
    labels = " ".join(sankey.node.label)
    for name in ["OpenAI", "Anthropic", "Oracle (OCI)", "Nvidia",
                 "SK hynix (HBM)", "TSMC", "Intel Foundry"]:
        assert name in labels, name
    assert len(sankey.link.value) == len(multilayer_flows())
    # Links tinted by source stage (blue/orange/green), not grey.
    colours = list(sankey.link.color)
    assert len(colours) == len(multilayer_flows())
    assert any(c.startswith("rgba(76,120,168") for c in colours)
    assert any(c.startswith("rgba(245,133,24") for c in colours)
    assert any(c.startswith("rgba(84,162,75") for c in colours)
    # Node centres within each column are spread so labels cannot
    # print over each other (tiny nodes included).
    from collections import defaultdict
    by_x = defaultdict(list)
    for x, y in zip(sankey.node.x, sankey.node.y):
        by_x[x].append(y)
    for column_ys in by_x.values():
        ordered = sorted(column_ys)
        gaps = [b - a for a, b in zip(ordered, ordered[1:])]
        assert min(gaps) >= 0.045, gaps


def test_multilayer_sankey_html():
    from ai_value_flow import multilayer_sankey_html
    html = multilayer_sankey_html()
    # Data embedded, hover path-tracing present, no external deps.
    for name in ["OpenAI", "Anthropic", "Oracle (OCI)", "Nvidia",
                 "SK hynix (HBM)", "TSMC", "Intel Foundry"]:
        assert name in html, name
    assert "trace(" in html and "hot" in html
    # No external dependencies (the SVG namespace URI is not one).
    assert "src=" not in html and "cdn" not in html.lower()
    assert "__PAYLOAD__" not in html


if __name__ == "__main__":
    test_validate()
    test_layers_top_to_bottom()
    test_rent_flows_are_disclosed_rates_only()
    test_capacity_now_not_above_peak()
    test_multilayer_conservation()
    test_multilayer_sankey_shape()
    test_multilayer_sankey_html()
    print("test_ai_value_flow: all tests passed")


