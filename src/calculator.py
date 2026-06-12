"""Calculation helpers for the Streamlit cross-border profit calculator."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd


@dataclass(frozen=True)
class PlatformPreset:
    id: str
    platform_name: str
    region: str
    platform_rate: float
    platform_fixed: float
    min_platform_fee: float
    payment_rate: float
    payment_fixed: float
    note: str


CURRENCIES = ["USD", "CNY", "EUR", "GBP", "CAD", "AUD", "JPY", "HKD", "SGD", "MYR", "THB", "VND", "MXN", "BRL"]

PLATFORM_PRESETS = [
    PlatformPreset("amazon_us_general", "Amazon US - 常见品类", "美国", 15.0, 0.0, 0.30, 0.0, 0.0, "常见 referral fee 估算模板；实际按类目变化。"),
    PlatformPreset("amazon_us_electronics", "Amazon US - 电子/电脑", "美国", 8.0, 0.0, 0.30, 0.0, 0.0, "电子、电脑等低佣金类目的估算模板。"),
    PlatformPreset("ebay_us_most", "eBay US - Most categories", "美国", 13.6, 0.40, 0.0, 0.0, 0.0, "常见 final value fee + 订单固定费估算。"),
    PlatformPreset("etsy_us", "Etsy US - 交易费+支付费", "美国", 6.5, 0.20, 0.0, 3.0, 0.25, "包含交易费、刊登费和美国支付手续费估算。"),
    PlatformPreset("walmart_us_general", "Walmart Marketplace US - 常见品类", "美国", 15.0, 0.0, 0.0, 0.0, 0.0, "常见 referral fee 估算；类目差异较大。"),
    PlatformPreset("tiktok_shop_us", "TikTok Shop US - 通用估算", "美国", 8.0, 0.0, 0.0, 0.0, 0.0, "平台费会按站点、类目和活动变化，适合作为初算。"),
    PlatformPreset("shopify_us_basic", "Shopify US - Basic 在线支付", "美国", 0.0, 0.0, 0.0, 2.9, 0.30, "自建站支付手续费估算；不含订阅费、应用费和广告费。"),
    PlatformPreset("shopify_us_international", "Shopify US - 国际卡估算", "美国", 0.0, 0.0, 0.0, 3.9, 0.30, "国际卡支付手续费估算；实际取决于支付通道。"),
    PlatformPreset("shopee_sea", "Shopee SEA - 跨境估算", "东南亚", 5.0, 0.0, 0.0, 2.0, 0.0, "佣金和交易费估算；站点、类目、活动差异较大。"),
    PlatformPreset("lazada_sea", "Lazada SEA - 跨境估算", "东南亚", 4.0, 0.0, 0.0, 2.0, 0.0, "佣金和支付费估算；站点和类目差异较大。"),
    PlatformPreset("aliexpress_low", "AliExpress - 低佣金类目", "全球", 5.0, 0.0, 0.0, 0.0, 0.0, "部分类目佣金估算模板。"),
    PlatformPreset("aliexpress_standard", "AliExpress - 标准类目", "全球", 8.0, 0.0, 0.0, 0.0, 0.0, "标准类目佣金估算模板。"),
    PlatformPreset("mercado_libre", "Mercado Libre - 拉美估算", "拉美", 16.0, 0.0, 0.0, 0.0, 0.0, "费用会按国家、类目和价格段变化，适合粗算。"),
    PlatformPreset("custom", "自定义平台", "自定义", 0.0, 0.0, 0.0, 0.0, 0.0, "完全手动输入平台费用。"),
]
PRESETS_BY_ID = {preset.id: preset for preset in PLATFORM_PRESETS}


def safe_float(value: Any, default: float = 0.0) -> float:
    if value is None or value == "":
        return default
    try:
        number = float(str(value).replace(",", "").replace("%", "").strip())
    except (TypeError, ValueError):
        return default
    return default if pd.isna(number) else number


def get_preset(preset_id: str) -> PlatformPreset:
    return PRESETS_BY_ID.get(preset_id, PRESETS_BY_ID["custom"])


def presets_dataframe() -> pd.DataFrame:
    return pd.DataFrame(
        [{"平台": p.platform_name, "区域": p.region, "平台抽成 %": p.platform_rate, "平台固定费": p.platform_fixed, "最低抽成": p.min_platform_fee, "支付手续费 %": p.payment_rate, "支付固定费": p.payment_fixed, "说明": p.note} for p in PLATFORM_PRESETS]
    )


def money(value: float, currency: str) -> str:
    return f"{currency} {safe_float(value):,.2f}"


def percent(value: float) -> str:
    return f"{safe_float(value) * 100:.2f}%"


def calculate_single_profit(params: dict[str, Any]) -> dict[str, Any]:
    preset = get_preset(str(params.get("platform_preset_id", "custom")))
    sale_currency = str(params.get("sale_currency") or "USD")
    cost_currency = str(params.get("cost_currency") or "CNY")
    sale_price = safe_float(params.get("sale_price"), 0.0)
    exchange_rate = 1.0 if sale_currency == cost_currency else max(safe_float(params.get("exchange_rate"), 1.0), 0.0)

    purchase_cost = safe_float(params.get("purchase_cost"), 0.0)
    logistics_cost = safe_float(params.get("local_cost"), 0.0) + safe_float(params.get("international_shipping"), 0.0)
    duty_tax = safe_float(params.get("duty_tax"), 0.0)
    ad_cost = safe_float(params.get("ad_cost"), 0.0)
    return_reserve = safe_float(params.get("return_reserve"), 0.0)
    other_cost = safe_float(params.get("other_cost"), 0.0)

    platform_rate = safe_float(params.get("platform_rate"), preset.platform_rate)
    platform_fixed = safe_float(params.get("platform_fixed"), preset.platform_fixed)
    min_platform_fee = safe_float(params.get("min_platform_fee"), preset.min_platform_fee)
    payment_rate = safe_float(params.get("payment_rate"), preset.payment_rate)
    payment_fixed = safe_float(params.get("payment_fixed"), preset.payment_fixed)

    revenue_cost = sale_price * exchange_rate
    platform_fee_sale = max(sale_price * platform_rate / 100, min_platform_fee) + platform_fixed
    payment_fee_sale = sale_price * payment_rate / 100 + payment_fixed
    platform_fee_cost = platform_fee_sale * exchange_rate
    payment_fee_cost = payment_fee_sale * exchange_rate
    total_cost = purchase_cost + logistics_cost + duty_tax + ad_cost + return_reserve + other_cost + platform_fee_cost + payment_fee_cost
    profit = revenue_cost - total_cost
    margin = profit / revenue_cost if revenue_cost else 0.0

    return {
        "product_name": str(params.get("product_name") or "未命名商品"),
        "platform": preset.platform_name,
        "sale_currency": sale_currency,
        "cost_currency": cost_currency,
        "sale_price": round(sale_price, 2),
        "exchange_rate": round(exchange_rate, 4),
        "revenue_cost": round(revenue_cost, 2),
        "purchase_cost": round(purchase_cost, 2),
        "logistics_cost": round(logistics_cost, 2),
        "duty_tax": round(duty_tax, 2),
        "ad_cost": round(ad_cost, 2),
        "return_reserve": round(return_reserve, 2),
        "other_cost": round(other_cost, 2),
        "platform_fee_sale": round(platform_fee_sale, 2),
        "payment_fee_sale": round(payment_fee_sale, 2),
        "platform_fee_cost": round(platform_fee_cost, 2),
        "payment_fee_cost": round(payment_fee_cost, 2),
        "total_cost": round(total_cost, 2),
        "profit": round(profit, 2),
        "margin": round(margin, 4),
    }


def horizontal_result_dataframe(result: dict[str, Any]) -> pd.DataFrame:
    cost_currency = str(result["cost_currency"])
    sale_currency = str(result["sale_currency"])
    return pd.DataFrame([
        {
            "商品": result["product_name"],
            "平台": result["platform"],
            "售价": money(result["sale_price"], sale_currency),
            "手动汇率": f"1 {sale_currency} = {result['exchange_rate']:,.4f} {cost_currency}",
            "销售收入": money(result["revenue_cost"], cost_currency),
            "采购成本": money(result["purchase_cost"], cost_currency),
            "物流/包装": money(result["logistics_cost"], cost_currency),
            "税费/清关": money(result["duty_tax"], cost_currency),
            "广告/获客": money(result["ad_cost"], cost_currency),
            "售后预留": money(result["return_reserve"], cost_currency),
            "其他成本": money(result["other_cost"], cost_currency),
            "平台抽成": money(result["platform_fee_cost"], cost_currency),
            "支付手续费": money(result["payment_fee_cost"], cost_currency),
            "单个商品总成本": money(result["total_cost"], cost_currency),
            "单个商品总利润": money(result["profit"], cost_currency),
            "利润率": percent(result["margin"]),
        }
    ])
