import pandas as pd

from src.calculator import (
    PLATFORM_PRESETS,
    calculate_single_profit,
    get_preset,
    horizontal_result_dataframe,
    presets_dataframe,
    safe_float,
)


def test_safe_float_handles_common_input_shapes():
    assert safe_float("1,234.50") == 1234.5
    assert safe_float("12%") == 12.0
    assert safe_float("", 7.2) == 7.2


def test_platform_presets_are_broad_enough_for_demo():
    names = [preset.platform_name for preset in PLATFORM_PRESETS]
    assert len(names) >= 10
    assert any("Amazon" in name for name in names)
    assert any("Shopee" in name for name in names)
    assert any("自定义" in name for name in names)


def test_get_preset_falls_back_to_custom():
    assert get_preset("missing").id == "custom"


def test_calculate_single_profit_outputs_required_values():
    result = calculate_single_profit(
        {
            "product_name": "DEMO",
            "platform_preset_id": "amazon_us_general",
            "sale_currency": "USD",
            "cost_currency": "CNY",
            "sale_price": 29.99,
            "exchange_rate": 7.2,
            "purchase_cost": 58,
            "local_cost": 5,
            "international_shipping": 26,
            "duty_tax": 0,
            "ad_cost": 12,
            "return_reserve": 0,
            "other_cost": 3,
        }
    )
    assert result["total_cost"] > 0
    assert result["profit"] > 0
    assert result["margin"] > 0


def test_min_platform_fee_is_applied_before_fixed_fee():
    result = calculate_single_profit(
        {
            "platform_preset_id": "custom",
            "sale_price": 1.0,
            "exchange_rate": 7.0,
            "platform_rate": 1.0,
            "min_platform_fee": 0.5,
            "platform_fixed": 0.2,
        }
    )
    assert result["platform_fee_sale"] == 0.7
    assert result["platform_fee_cost"] == 4.9


def test_same_currency_uses_rate_one():
    result = calculate_single_profit(
        {
            "sale_currency": "CNY",
            "cost_currency": "CNY",
            "sale_price": 100,
            "exchange_rate": 9.9,
        }
    )
    assert result["exchange_rate"] == 1.0
    assert result["revenue_cost"] == 100


def test_horizontal_result_dataframe_contains_main_columns():
    result = calculate_single_profit({"sale_price": 100, "exchange_rate": 7.0})
    df = horizontal_result_dataframe(result)
    assert isinstance(df, pd.DataFrame)
    assert "单个商品总成本" in df.columns
    assert "单个商品总利润" in df.columns
    assert "售价" in df.columns
    assert "利润率" in df.columns


def test_presets_dataframe_has_editable_fee_columns():
    df = presets_dataframe()
    assert "平台抽成 %" in df.columns
    assert "支付手续费 %" in df.columns
    assert "说明" in df.columns
