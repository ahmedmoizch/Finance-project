from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]

def test_gold_model_has_key_columns():
    sql = (ROOT / "dbt-files/models/gold/crypto.sql").read_text(encoding="utf-8").lower()
    for col in ["market_pair", "event_ts", "last_price", "price_direction", "daily_change_rank"]:
        assert col in sql, f"Missing {col} in Gold model"

def test_dbt_project_exists():
    cfg = yaml.safe_load((ROOT / "dbt-files/dbt_project.yml").read_text(encoding="utf-8"))
    assert cfg.get("name")

def test_flask_app_exists():
    assert (ROOT / "app/main.py").exists()

def test_flask_apps_exists():
    assert (ROOT / "apps/mains.py").exists()