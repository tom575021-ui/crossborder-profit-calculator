from io import BytesIO
from pathlib import Path

import pandas as pd

from src.calculator import (
    BATCH_REQUIRED_COLUMNS,
    calculate_ad_cost,
    calculate_platform_price_comparison,
    calculate_single_profit,
    create_sample_products_template,
    validate_required_columns,
)


def test_calculate_ad_cost_weekly_allocation():
    params = {
        "ad_mode": "按周广告费平摊",
        "weekly_ad_spend": 700.0,
        "weekly_orders": 70,
    }
    assert calculate_ad_cost(params) == 10.0


def test_calculate_ad_cost_monthly_allocation():
    params = {
        "ad_mode": "按月广告费平摊",
        "monthly_ad_spend": 1200.0,
        "monthly_orders": 160,
    }
    assert calculate_ad_cost(params) == 7.5


def test_calculate_single_profit_outputs_main_fields():
    result = calculate_single_profit(
        {
            "purchase_cost": 50.0,
            "domestic_shipping": 3.0,
            "packaging_cost": 2.0,
            "labor_cost": 1.0,
            "international_shipping": 35.0,
            "platform_fee_rate_percent": 5.0,
            "payment_fee_rate_percent": 3.0,
            "fx_loss_rate_percent": 1.0,
            "target_profit_rate_percent": 30.0,
            "pricing_mode": "根据目标利润率反推售价",
            "quantity": 2,
        }
    )
    assert result["suggested_price"] > 0
    assert "unit_profit" in result
    assert "profit_margin" in result


def test_calculate_platform_price_comparison_outputs_rows():
    comparison = calculate_platform_price_comparison(
        {"target_profit_rate_percent": 30.0},
        [
            {
                "platform_name": "Shopify",
                "platform_fee_rate": 2.0,
                "payment_fee_rate": 3.0,
                "fixed_fee": 0.0,
                "service_fee": 0.0,
                "tax_rate": 0.0,
                "fx_loss_rate": 1.0,
            }
        ],
    )
    assert not comparison.empty
    assert "平台" in comparison.columns
    assert comparison.loc[0, "平台"] == "Shopify"


def test_validate_required_columns_identifies_missing_columns():
    df = pd.DataFrame({"sku": ["A001"]})
    missing = validate_required_columns(df, ["sku", "product_name"])
    assert missing == ["product_name"]


def test_create_sample_products_template_returns_bytesio():
    output = create_sample_products_template()
    assert isinstance(output, BytesIO)
    assert output.getbuffer().nbytes > 0


def test_src_calculator_importable_and_required_columns_available():
    assert "sku" in BATCH_REQUIRED_COLUMNS
    assert "exchange_rate" in BATCH_REQUIRED_COLUMNS


def test_app_uses_separate_streamlit_number_input_helpers():
    app_text = Path("app.py").read_text(encoding="utf-8")
    assert "def float_input" in app_text
    assert "def int_input" in app_text
    assert 'format="%.2f"' in app_text
    assert 'format="%d"' in app_text
