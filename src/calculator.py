"""Core calculations and Excel helpers for the Streamlit app."""

from __future__ import annotations

from io import BytesIO
from typing import Any, Iterable

import pandas as pd


FEE_TOO_HIGH_MESSAGE = (
    "费率合计过高，无法计算合理售价，请降低平台费率、支付费率、税费或目标利润率。"
)

BATCH_REQUIRED_COLUMNS = [
    "sku",
    "product_name",
    "purchase_cost",
    "domestic_shipping",
    "packaging_cost",
    "labor_cost",
    "other_fixed_cost",
    "product_weight_g",
    "international_shipping",
    "warehouse_fee",
    "last_mile_fee",
    "insurance_loss_cost",
    "platform",
    "platform_fee_rate_percent",
    "payment_fee_rate_percent",
    "fixed_fee",
    "service_fee",
    "tax_rate_percent",
    "fx_loss_rate_percent",
    "ad_mode",
    "ad_cost_per_order",
    "weekly_ad_spend",
    "weekly_orders",
    "monthly_ad_spend",
    "monthly_orders",
    "return_rate_percent",
    "return_loss_per_return",
    "after_sales_loss_rate_percent",
    "target_profit_rate_percent",
    "target_unit_profit",
    "pricing_mode",
    "input_selling_price",
    "quantity",
    "exchange_rate",
]

BATCH_OUTPUT_COLUMNS = [
    "sku",
    "product_name",
    "platform",
    "suggested_price",
    "break_even_price",
    "unit_profit",
    "profit_margin",
    "cost_profit_rate",
    "ad_cost_per_order",
    "actual_total_cost",
    "total_revenue",
    "total_cost",
    "total_profit",
    "warning_notes",
]

DEFAULT_PLATFORM_PRESETS = [
    {"platform_name": "Shopify", "platform_fee_rate": 2.0, "payment_fee_rate": 3.0, "fixed_fee": 0.0, "service_fee": 0.0, "tax_rate": 0.0, "fx_loss_rate": 1.0},
    {"platform_name": "Amazon", "platform_fee_rate": 12.0, "payment_fee_rate": 3.0, "fixed_fee": 0.0, "service_fee": 0.0, "tax_rate": 0.0, "fx_loss_rate": 1.0},
    {"platform_name": "eBay", "platform_fee_rate": 10.0, "payment_fee_rate": 3.0, "fixed_fee": 0.0, "service_fee": 0.0, "tax_rate": 0.0, "fx_loss_rate": 1.0},
    {"platform_name": "Etsy", "platform_fee_rate": 8.0, "payment_fee_rate": 3.0, "fixed_fee": 0.0, "service_fee": 0.0, "tax_rate": 0.0, "fx_loss_rate": 1.0},
    {"platform_name": "TikTok Shop", "platform_fee_rate": 6.0, "payment_fee_rate": 3.0, "fixed_fee": 0.0, "service_fee": 0.0, "tax_rate": 0.0, "fx_loss_rate": 1.0},
    {"platform_name": "Temu", "platform_fee_rate": 8.0, "payment_fee_rate": 3.0, "fixed_fee": 0.0, "service_fee": 0.0, "tax_rate": 0.0, "fx_loss_rate": 1.0},
    {"platform_name": "Shopee", "platform_fee_rate": 7.0, "payment_fee_rate": 3.0, "fixed_fee": 0.0, "service_fee": 0.0, "tax_rate": 0.0, "fx_loss_rate": 1.0},
    {"platform_name": "Lazada", "platform_fee_rate": 7.0, "payment_fee_rate": 3.0, "fixed_fee": 0.0, "service_fee": 0.0, "tax_rate": 0.0, "fx_loss_rate": 1.0},
    {"platform_name": "DHgate", "platform_fee_rate": 8.0, "payment_fee_rate": 3.0, "fixed_fee": 0.0, "service_fee": 0.0, "tax_rate": 0.0, "fx_loss_rate": 1.0},
    {"platform_name": "AliExpress", "platform_fee_rate": 8.0, "payment_fee_rate": 3.0, "fixed_fee": 0.0, "service_fee": 0.0, "tax_rate": 0.0, "fx_loss_rate": 1.0},
    {"platform_name": "Custom", "platform_fee_rate": 5.0, "payment_fee_rate": 3.0, "fixed_fee": 0.0, "service_fee": 0.0, "tax_rate": 0.0, "fx_loss_rate": 1.0},
]


def _is_blank(value: Any) -> bool:
    if value is None:
        return True
    if isinstance(value, str) and value.strip() == "":
        return True
    try:
        return bool(pd.isna(value))
    except (TypeError, ValueError):
        return False


def safe_float(value: Any, default: float = 0.0) -> float:
    """Convert a value to float, falling back for None, blanks, and NaN."""
    if _is_blank(value):
        return float(default)
    try:
        if isinstance(value, str):
            value = value.strip().replace(",", "")
            if value.endswith("%"):
                value = value[:-1]
        number = float(value)
        if pd.isna(number):
            return float(default)
        return number
    except (TypeError, ValueError):
        return float(default)


def safe_int(value: Any, default: int = 0) -> int:
    """Convert a value to int, falling back for None, blanks, and NaN."""
    try:
        return int(round(safe_float(value, float(default))))
    except (TypeError, ValueError):
        return int(default)


def percent_to_rate(value: Any) -> float:
    """Convert a percentage input such as 5.0 to decimal rate 0.05."""
    return safe_float(value, 0.0) / 100.0


def _first_value(params: dict[str, Any], keys: str | Iterable[str], default: Any = None) -> Any:
    if isinstance(keys, str):
        keys = [keys]
    for key in keys:
        if key in params and not _is_blank(params[key]):
            return params[key]
    return default


def _get_float(params: dict[str, Any], keys: str | Iterable[str], default: float = 0.0) -> float:
    return safe_float(_first_value(params, keys, default), default)


def _get_int(params: dict[str, Any], keys: str | Iterable[str], default: int = 0) -> int:
    return safe_int(_first_value(params, keys, default), default)


def _get_rate(params: dict[str, Any], keys: str | Iterable[str], default: float = 0.0) -> float:
    return percent_to_rate(_first_value(params, keys, default))


def _mode_text(value: Any) -> str:
    return str(value or "").strip().lower()


def calculate_ad_cost(params: dict[str, Any]) -> float:
    """Calculate allocated advertising cost per order."""
    mode = _mode_text(_first_value(params, ["ad_mode", "广告费统计周期"], "不使用广告费"))
    if any(token in mode for token in ["不使用", "none", "no ad", "no_ad", "不用"]):
        return 0.0
    if any(token in mode for token in ["周", "week"]):
        weekly_orders = _get_int(params, ["weekly_orders", "周订单数"], 0)
        if weekly_orders <= 0:
            raise ValueError("周订单数必须大于 0，才能计算周广告费平摊。")
        return _get_float(params, ["weekly_ad_spend", "周广告费总额"], 0.0) / weekly_orders
    if any(token in mode for token in ["月", "month"]):
        monthly_orders = _get_int(params, ["monthly_orders", "月订单数"], 0)
        if monthly_orders <= 0:
            raise ValueError("月订单数必须大于 0，才能计算月广告费平摊。")
        return _get_float(params, ["monthly_ad_spend", "月广告费总额"], 0.0) / monthly_orders
    if any(token in mode for token in ["每单", "per order", "per_order", "order"]):
        return _get_float(params, ["ad_cost_per_order", "每单广告费"], 0.0)
    return 0.0


def _pricing_mode(params: dict[str, Any]) -> str:
    mode = _mode_text(_first_value(params, "pricing_mode", "根据目标利润率反推售价"))
    if any(token in mode for token in ["单件", "unit", "target_unit_profit"]):
        return "target_unit_profit"
    if any(token in mode for token in ["输入售价", "input", "manual"]):
        return "input_price"
    return "target_margin"


def _round_money(value: Any) -> float:
    return round(safe_float(value, 0.0), 2)


def _round_rate(value: Any) -> float:
    return round(safe_float(value, 0.0), 4)


def _format_percent(rate: float) -> str:
    return f"{rate * 100:.2f}%"


def _build_warning_notes(result: dict[str, Any]) -> list[str]:
    notes: list[str] = []
    selling_price = safe_float(result.get("selling_price"), 0.0)
    actual_total_cost = safe_float(result.get("actual_total_cost"), 0.0)
    profit_margin = safe_float(result.get("profit_margin"), 0.0)

    if result.get("error_message"):
        notes.append(str(result["error_message"]))
    if selling_price > 0 and profit_margin < 0.15:
        notes.append("利润率偏低，建议提高售价、降低广告费或优化物流成本。")
    if selling_price > 0 and safe_float(result.get("ad_cost_per_order"), 0.0) / selling_price > 0.20:
        notes.append("广告成本占比偏高，需要优化投放或提高客单价。")
    if actual_total_cost > 0 and safe_float(result.get("international_shipping"), 0.0) / actual_total_cost > 0.35:
        notes.append("物流成本偏高，可以考虑轻量化包装、合仓或优化物流渠道。")
    if actual_total_cost > 0 and safe_float(result.get("return_loss_cost"), 0.0) / actual_total_cost > 0.10:
        notes.append("退货损耗偏高，需要优化尺码说明、详情页和售后策略。")
    platform_payment = safe_float(result.get("platform_fee"), 0.0) + safe_float(result.get("payment_fee"), 0.0)
    if selling_price > 0 and platform_payment / selling_price > 0.20:
        notes.append("平台抽成较高，可以对比独立站或其他平台。")
    if profit_margin > 0.30:
        notes.append("当前利润结构较健康，可以作为上架价格参考。")
    return notes


def calculate_single_profit(params: dict[str, Any]) -> dict[str, Any]:
    """Calculate one product's price, cost, and profit in RMB."""
    purchase_cost = _get_float(params, "purchase_cost", 50.0)
    domestic_shipping = _get_float(params, "domestic_shipping", 3.0)
    packaging_cost = _get_float(params, "packaging_cost", 2.0)
    labor_cost = _get_float(params, "labor_cost", 1.0)
    other_fixed_cost = _get_float(params, "other_fixed_cost", 0.0)
    product_weight_g = _get_float(params, "product_weight_g", 500.0)

    international_shipping = _get_float(params, "international_shipping", 35.0)
    warehouse_fee = _get_float(params, "warehouse_fee", 0.0)
    last_mile_fee = _get_float(params, "last_mile_fee", 0.0)
    return_processing_cost = _get_float(params, "return_processing_cost", 0.0)
    insurance_loss_cost = _get_float(params, "insurance_loss_cost", 0.0)

    platform_fee_rate = _get_rate(params, ["platform_fee_rate_percent", "platform_fee_rate", "平台佣金率"], 0.0)
    payment_fee_rate = _get_rate(params, ["payment_fee_rate_percent", "payment_fee_rate", "支付手续费率"], 3.0)
    fixed_fee = _get_float(params, ["fixed_fee", "每单固定手续费"], 0.0)
    service_fee = _get_float(params, ["service_fee", "平台服务费"], 0.0)
    tax_rate = _get_rate(params, ["tax_rate_percent", "tax_rate", "交易税费"], 0.0)
    fx_loss_rate = _get_rate(params, ["fx_loss_rate_percent", "fx_loss_rate", "提现损耗"], 1.0)
    after_sales_loss_rate = _get_rate(params, ["after_sales_loss_rate_percent", "after_sales_loss_rate"], 0.0)
    non_recoverable_platform_fee_rate = _get_rate(
        params,
        ["non_recoverable_platform_fee_rate_percent", "non_recoverable_platform_fee_rate"],
        0.0,
    )

    return_rate = _get_rate(params, ["return_rate_percent", "return_rate"], 5.0)
    return_loss_per_return = _get_float(params, "return_loss_per_return", 20.0)
    target_profit_rate = _get_rate(params, ["target_profit_rate_percent", "target_profit_rate"], 30.0)
    target_unit_profit = _get_float(params, "target_unit_profit", 20.0)
    quantity = max(_get_int(params, "quantity", 1), 0)
    exchange_rate = max(_get_float(params, "exchange_rate", 7.2), 0.0001)
    settlement_currency = str(_first_value(params, "settlement_currency", "RMB")).upper()

    base_cost = purchase_cost + domestic_shipping + packaging_cost + labor_cost + other_fixed_cost
    logistics_cost = international_shipping + warehouse_fee + last_mile_fee + return_processing_cost + insurance_loss_cost
    ad_cost_per_order = calculate_ad_cost(params)
    return_loss_cost = return_rate * return_loss_per_return
    total_cost_before_percentage_fees = base_cost + logistics_cost + ad_cost_per_order + return_loss_cost + service_fee
    fixed_cost_before_percentage_fees = total_cost_before_percentage_fees + fixed_fee
    percentage_fee_rate = (
        platform_fee_rate
        + payment_fee_rate
        + tax_rate
        + fx_loss_rate
        + after_sales_loss_rate
        + return_rate * non_recoverable_platform_fee_rate
    )

    error_message = ""
    break_even_denominator = 1.0 - percentage_fee_rate
    if break_even_denominator <= 0:
        error_message = FEE_TOO_HIGH_MESSAGE
        break_even_price = 0.0
    else:
        break_even_price = fixed_cost_before_percentage_fees / break_even_denominator

    mode = _pricing_mode(params)
    input_selling_price = _get_float(params, "input_selling_price", 100.0)
    if settlement_currency == "USD":
        input_selling_price *= exchange_rate

    if mode == "target_margin":
        denominator = 1.0 - percentage_fee_rate - target_profit_rate
        if denominator <= 0:
            error_message = FEE_TOO_HIGH_MESSAGE
            selling_price = 0.0
        else:
            selling_price = fixed_cost_before_percentage_fees / denominator
    elif mode == "target_unit_profit":
        denominator = 1.0 - percentage_fee_rate
        if denominator <= 0:
            error_message = FEE_TOO_HIGH_MESSAGE
            selling_price = 0.0
        else:
            selling_price = (fixed_cost_before_percentage_fees + target_unit_profit) / denominator
    else:
        selling_price = max(input_selling_price, 0.0)

    suggested_price = selling_price
    platform_fee = selling_price * platform_fee_rate
    payment_fee = selling_price * payment_fee_rate + fixed_fee
    tax_cost = selling_price * tax_rate
    fx_loss = selling_price * fx_loss_rate
    after_sales_loss = selling_price * after_sales_loss_rate
    non_recoverable_platform_fee = selling_price * return_rate * non_recoverable_platform_fee_rate
    actual_total_cost = (
        base_cost
        + logistics_cost
        + ad_cost_per_order
        + return_loss_cost
        + service_fee
        + platform_fee
        + payment_fee
        + tax_cost
        + fx_loss
        + after_sales_loss
        + non_recoverable_platform_fee
    )
    unit_profit = selling_price - actual_total_cost
    profit_margin = unit_profit / selling_price if selling_price > 0 else 0.0
    cost_profit_rate = unit_profit / actual_total_cost if actual_total_cost > 0 else 0.0
    total_revenue = selling_price * quantity
    total_cost = actual_total_cost * quantity
    total_profit = unit_profit * quantity

    result = {
        "sku": _first_value(params, "sku", ""),
        "product_name": _first_value(params, "product_name", ""),
        "platform": _first_value(params, "platform", "Custom"),
        "settlement_currency": settlement_currency,
        "exchange_rate": exchange_rate,
        "pricing_mode": mode,
        "quantity": quantity,
        "purchase_cost": purchase_cost,
        "domestic_shipping": domestic_shipping,
        "packaging_cost": packaging_cost,
        "labor_cost": labor_cost,
        "other_fixed_cost": other_fixed_cost,
        "product_weight_g": product_weight_g,
        "international_shipping": international_shipping,
        "warehouse_fee": warehouse_fee,
        "last_mile_fee": last_mile_fee,
        "return_processing_cost": return_processing_cost,
        "insurance_loss_cost": insurance_loss_cost,
        "base_cost": base_cost,
        "logistics_cost": logistics_cost,
        "ad_cost_per_order": ad_cost_per_order,
        "return_loss_cost": return_loss_cost,
        "service_fee": service_fee,
        "fixed_fee": fixed_fee,
        "platform_fee_rate": platform_fee_rate,
        "payment_fee_rate": payment_fee_rate,
        "tax_rate": tax_rate,
        "fx_loss_rate": fx_loss_rate,
        "after_sales_loss_rate": after_sales_loss_rate,
        "non_recoverable_platform_fee_rate": non_recoverable_platform_fee_rate,
        "target_profit_rate": target_profit_rate,
        "target_unit_profit": target_unit_profit,
        "total_cost_before_percentage_fees": total_cost_before_percentage_fees,
        "fixed_cost_before_percentage_fees": fixed_cost_before_percentage_fees,
        "percentage_fee_rate": percentage_fee_rate,
        "break_even_price": break_even_price,
        "selling_price": selling_price,
        "suggested_price": suggested_price,
        "suggested_price_usd": suggested_price / exchange_rate,
        "selling_price_usd": selling_price / exchange_rate,
        "platform_fee": platform_fee,
        "payment_fee": payment_fee,
        "tax_cost": tax_cost,
        "fx_loss": fx_loss,
        "after_sales_loss": after_sales_loss,
        "non_recoverable_platform_fee": non_recoverable_platform_fee,
        "actual_total_cost": actual_total_cost,
        "unit_profit": unit_profit,
        "profit_margin": profit_margin,
        "cost_profit_rate": cost_profit_rate,
        "total_revenue": total_revenue,
        "total_cost": total_cost,
        "total_profit": total_profit,
        "error_message": error_message,
        "input_parameters": dict(params),
    }

    money_keys = [
        "exchange_rate", "purchase_cost", "domestic_shipping", "packaging_cost", "labor_cost", "other_fixed_cost",
        "product_weight_g", "international_shipping", "warehouse_fee", "last_mile_fee", "return_processing_cost",
        "insurance_loss_cost", "base_cost", "logistics_cost", "ad_cost_per_order", "return_loss_cost", "service_fee",
        "fixed_fee", "total_cost_before_percentage_fees", "fixed_cost_before_percentage_fees", "break_even_price",
        "selling_price", "suggested_price", "suggested_price_usd", "selling_price_usd", "platform_fee", "payment_fee",
        "tax_cost", "fx_loss", "after_sales_loss", "non_recoverable_platform_fee", "actual_total_cost", "unit_profit",
        "total_revenue", "total_cost", "total_profit",
    ]
    rate_keys = [
        "platform_fee_rate", "payment_fee_rate", "tax_rate", "fx_loss_rate", "after_sales_loss_rate",
        "non_recoverable_platform_fee_rate", "target_profit_rate", "percentage_fee_rate", "profit_margin", "cost_profit_rate",
    ]
    for key in money_keys:
        result[key] = _round_money(result[key])
    for key in rate_keys:
        result[key] = _round_rate(result[key])

    result["warning_notes"] = _build_warning_notes(result)
    result["warning_notes_text"] = "；".join(result["warning_notes"])
    return result


def calculate_platform_price_comparison(params: dict[str, Any], platform_presets: list[dict[str, Any]]) -> pd.DataFrame:
    """Calculate target-margin suggested prices across editable platform presets."""
    rows: list[dict[str, Any]] = []
    for preset in platform_presets:
        platform_name = str(preset.get("platform_name", "Custom"))
        preset_params = dict(params)
        preset_params.update(
            {
                "platform": platform_name,
                "platform_fee_rate_percent": preset.get("platform_fee_rate", 0.0),
                "payment_fee_rate_percent": preset.get("payment_fee_rate", 0.0),
                "fixed_fee": preset.get("fixed_fee", 0.0),
                "service_fee": preset.get("service_fee", 0.0),
                "tax_rate_percent": preset.get("tax_rate", 0.0),
                "fx_loss_rate_percent": preset.get("fx_loss_rate", 0.0),
                "pricing_mode": "根据目标利润率反推售价",
            }
        )
        result = calculate_single_profit(preset_params)
        rows.append(
            {
                "平台": platform_name,
                "平台佣金率": _format_percent(result["platform_fee_rate"]),
                "支付手续费率": _format_percent(result["payment_fee_rate"]),
                "固定手续费": result["fixed_fee"],
                "目标利润率": _format_percent(result["target_profit_rate"]),
                "保本售价": result["break_even_price"],
                "建议售价": result["suggested_price"],
                "单件净利润": result["unit_profit"],
                "实际利润率": _format_percent(result["profit_margin"]),
                "广告费平摊": result["ad_cost_per_order"],
                "总成本": result["actual_total_cost"],
            }
        )
    return pd.DataFrame(rows)


def validate_required_columns(df: pd.DataFrame, required_columns: list[str]) -> list[str]:
    """Return required columns missing from a DataFrame."""
    existing = set(df.columns)
    return [column for column in required_columns if column not in existing]


def calculate_batch_profit(df: pd.DataFrame) -> pd.DataFrame:
    """Run the single-product calculation for every uploaded Excel row."""
    records: list[dict[str, Any]] = []
    for _, row in df.iterrows():
        params = row.to_dict()
        try:
            result = calculate_single_profit(params)
            record = {
                "sku": params.get("sku", ""),
                "product_name": params.get("product_name", ""),
                "platform": params.get("platform", "Custom"),
                "suggested_price": result["suggested_price"],
                "break_even_price": result["break_even_price"],
                "unit_profit": result["unit_profit"],
                "profit_margin": result["profit_margin"],
                "cost_profit_rate": result["cost_profit_rate"],
                "ad_cost_per_order": result["ad_cost_per_order"],
                "actual_total_cost": result["actual_total_cost"],
                "total_revenue": result["total_revenue"],
                "total_cost": result["total_cost"],
                "total_profit": result["total_profit"],
                "warning_notes": result["warning_notes_text"],
            }
        except Exception as exc:
            record = {
                "sku": params.get("sku", ""),
                "product_name": params.get("product_name", ""),
                "platform": params.get("platform", "Custom"),
                "suggested_price": 0.0,
                "break_even_price": 0.0,
                "unit_profit": 0.0,
                "profit_margin": 0.0,
                "cost_profit_rate": 0.0,
                "ad_cost_per_order": 0.0,
                "actual_total_cost": 0.0,
                "total_revenue": 0.0,
                "total_cost": 0.0,
                "total_profit": 0.0,
                "warning_notes": str(exc),
            }
        records.append(record)
    return pd.DataFrame(records, columns=BATCH_OUTPUT_COLUMNS)


def create_excel_download(df: pd.DataFrame) -> BytesIO:
    """Create an Excel workbook in memory."""
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="calculated_profit")
    output.seek(0)
    return output


def create_sample_products_template() -> BytesIO:
    """Create the batch-upload template with three sample products."""
    data = [
        {
            "sku": "SHOE-SHOPIFY-001", "product_name": "女鞋 Shopify 示例", "purchase_cost": 58.0,
            "domestic_shipping": 4.0, "packaging_cost": 3.0, "labor_cost": 2.0, "other_fixed_cost": 0.0,
            "product_weight_g": 650.0, "international_shipping": 42.0, "warehouse_fee": 1.5, "last_mile_fee": 8.0,
            "insurance_loss_cost": 1.0, "platform": "Shopify", "platform_fee_rate_percent": 2.0,
            "payment_fee_rate_percent": 3.0, "fixed_fee": 0.0, "service_fee": 0.0, "tax_rate_percent": 0.0,
            "fx_loss_rate_percent": 1.0, "ad_mode": "按每单广告费", "ad_cost_per_order": 18.0,
            "weekly_ad_spend": 0.0, "weekly_orders": 1, "monthly_ad_spend": 0.0, "monthly_orders": 1,
            "return_rate_percent": 5.0, "return_loss_per_return": 20.0, "after_sales_loss_rate_percent": 0.0,
            "target_profit_rate_percent": 30.0, "target_unit_profit": 30.0,
            "pricing_mode": "根据目标利润率反推售价", "input_selling_price": 160.0, "quantity": 10, "exchange_rate": 7.2,
        },
        {
            "sku": "CAM-EBAY-002", "product_name": "运动相机配件 eBay 示例", "purchase_cost": 32.0,
            "domestic_shipping": 3.0, "packaging_cost": 2.5, "labor_cost": 1.5, "other_fixed_cost": 0.0,
            "product_weight_g": 280.0, "international_shipping": 26.0, "warehouse_fee": 1.0, "last_mile_fee": 6.0,
            "insurance_loss_cost": 0.5, "platform": "eBay", "platform_fee_rate_percent": 10.0,
            "payment_fee_rate_percent": 3.0, "fixed_fee": 0.0, "service_fee": 0.0, "tax_rate_percent": 0.0,
            "fx_loss_rate_percent": 1.0, "ad_mode": "按周广告费平摊", "ad_cost_per_order": 0.0,
            "weekly_ad_spend": 700.0, "weekly_orders": 70, "monthly_ad_spend": 0.0, "monthly_orders": 1,
            "return_rate_percent": 4.0, "return_loss_per_return": 15.0, "after_sales_loss_rate_percent": 0.0,
            "target_profit_rate_percent": 28.0, "target_unit_profit": 20.0,
            "pricing_mode": "根据目标利润率反推售价", "input_selling_price": 120.0, "quantity": 25, "exchange_rate": 7.2,
        },
        {
            "sku": "3DP-ETSY-003", "product_name": "3D 打印配件 Etsy 示例", "purchase_cost": 18.0,
            "domestic_shipping": 2.0, "packaging_cost": 1.5, "labor_cost": 3.0, "other_fixed_cost": 0.0,
            "product_weight_g": 120.0, "international_shipping": 18.0, "warehouse_fee": 0.5, "last_mile_fee": 5.0,
            "insurance_loss_cost": 0.5, "platform": "Etsy", "platform_fee_rate_percent": 8.0,
            "payment_fee_rate_percent": 3.0, "fixed_fee": 0.0, "service_fee": 0.0, "tax_rate_percent": 0.0,
            "fx_loss_rate_percent": 1.0, "ad_mode": "按月广告费平摊", "ad_cost_per_order": 0.0,
            "weekly_ad_spend": 0.0, "weekly_orders": 1, "monthly_ad_spend": 1200.0, "monthly_orders": 160,
            "return_rate_percent": 3.0, "return_loss_per_return": 12.0, "after_sales_loss_rate_percent": 0.0,
            "target_profit_rate_percent": 35.0, "target_unit_profit": 18.0,
            "pricing_mode": "根据目标利润率反推售价", "input_selling_price": 80.0, "quantity": 50, "exchange_rate": 7.2,
        },
    ]
    return create_excel_download(pd.DataFrame(data, columns=BATCH_REQUIRED_COLUMNS))


def create_single_result_workbook(result: dict[str, Any], cost_breakdown: pd.DataFrame, platform_comparison: pd.DataFrame) -> BytesIO:
    """Create a multi-sheet workbook for one product calculation."""
    input_parameters = result.get("input_parameters", {})
    input_df = pd.DataFrame([{"参数": key, "值": value} for key, value in input_parameters.items()])
    quote_df = pd.DataFrame(
        [
            {"指标": "建议售价（RMB）", "数值": result.get("suggested_price", 0.0)},
            {"指标": "建议售价（USD）", "数值": result.get("suggested_price_usd", 0.0)},
            {"指标": "保本售价（RMB）", "数值": result.get("break_even_price", 0.0)},
            {"指标": "单件净利润", "数值": result.get("unit_profit", 0.0)},
            {"指标": "实际利润率", "数值": result.get("profit_margin", 0.0)},
            {"指标": "成本利润率", "数值": result.get("cost_profit_rate", 0.0)},
            {"指标": "批量总收入", "数值": result.get("total_revenue", 0.0)},
            {"指标": "批量总成本", "数值": result.get("total_cost", 0.0)},
            {"指标": "批量总利润", "数值": result.get("total_profit", 0.0)},
            {"指标": "报价建议", "数值": result.get("warning_notes_text", "")},
        ]
    )
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        input_df.to_excel(writer, index=False, sheet_name="输入参数")
        cost_breakdown.to_excel(writer, index=False, sheet_name="成本拆解")
        quote_df.to_excel(writer, index=False, sheet_name="报价结果")
        platform_comparison.to_excel(writer, index=False, sheet_name="平台对比表")
    output.seek(0)
    return output
