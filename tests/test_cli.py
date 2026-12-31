import json

from northline.cli import main


def test_catalog_list(capsys) -> None:
    assert main(["catalog", "list", "--category", "grocery"]) == 0
    payload = json.loads(capsys.readouterr().out)
    skus = {row["sku"] for row in payload["products"]}
    assert skus == {"OIL-OLIVE", "HNY-WILD"}


def test_quote_command(capsys) -> None:
    assert main(["quote", "--customer", "C100", "--sku", "TEA-EARL", "--qty", "3"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["ok"] is True
    assert payload["total"] == "52.62"


def test_unknown_customer_returns_error(capsys) -> None:
    assert main(["quote", "--customer", "C999", "--sku", "TEA-EARL", "--qty", "1"]) == 1
    payload = json.loads(capsys.readouterr().out)
    assert payload["ok"] is False
