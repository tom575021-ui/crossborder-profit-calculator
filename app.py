import pandas as pd
import streamlit as st

from src.calculator import (
    BATCH_REQUIRED_COLUMNS,
    DEFAULT_PLATFORM_PRESETS,
    calculate_batch_profit,
    calculate_platform_price_comparison,
    calculate_single_profit,
    create_excel_download,
    create_sample_products_template,
    create_single_result_workbook,
    safe_float,
    validate_required_columns,
)


st.set_page_config(page_title="跨境电商利润核算与平台定价计算器", layout="wide")


def float_input(label, value=0.0, min_value=0.0, max_value=None, step=0.1, help_text=None):
    return float(
        st.number_input(
            label,
            min_value=float(min_value) if min_value is not None else None,
            max_value=float(max_value) if max_value is not None else None,
            value=float(value),
            step=float(step),
            format="%.2f",
            help=help_text,
        )
    )


def int_input(label, value=1, min_value=0, max_value=None, step=1, help_text=None):
    return int(
        st.number_input(
            label,
            min_value=int(min_value) if min_value is not None else None,
            max_value=int(max_value) if max_value is not None else None,
            value=int(value),
            step=int(step),
            format="%d",
            help=help_text,
        )
    )


def format_rmb(value):
    return f"¥{safe_float(value):,.2f}"


def format_percent(value):
    return f"{safe_float(value) * 100:.2f}%"


def format_price(value, currency, exchange_rate):
    rmb = safe_float(value)
    if currency == "USD":
        return "$" + f"{rmb / exchange_rate:,.2f} / ¥{rmb:,.2f}"
    return format_rmb(rmb)


st.title("跨境电商利润核算与平台定价计算器")
st.caption(
    "输入商品成本、运费、平台费、支付费、广告费、退货率和目标利润率，"
    "自动计算单品利润、建议售价、不同平台售价和批量订单利润。"
)
st.info("以下平台费率为计算示例，不代表官方实时费率，请根据你的店铺后台实际费率修改。")

platform_names = [preset["platform_name"] for preset in DEFAULT_PLATFORM_PRESETS]
platform_defaults = {preset["platform_name"]: preset for preset in DEFAULT_PLATFORM_PRESETS}

with st.container():
    st.subheader("基础商品成本")
    col1, col2, col3 = st.columns(3)
    with col1:
        product_name = st.text_input("商品名称 / SKU", value="DEMO-SKU-001")
        purchase_cost = float_input("采购成本（元 / 件）", 50.0, step=1.0)
        domestic_shipping = float_input("国内运费（元 / 件）", 3.0)
    with col2:
        packaging_cost = float_input("包装成本（元 / 件）", 2.0)
        labor_cost = float_input("质检 / 贴标 / 人工成本（元 / 件）", 1.0)
        other_fixed_cost = float_input("其他固定成本（元 / 件）", 0.0)
    with col3:
        product_weight_g = float_input("商品重量（g）", 500.0, step=10.0)
        settlement_currency = st.radio("售价币种", ["RMB", "USD"], horizontal=True)
        exchange_rate = float_input("RMB/USD 汇率", 7.2, min_value=0.01, step=0.1)

with st.container():
    st.subheader("物流与包装成本")
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        international_shipping = float_input("国际运费（元 / 件）", 35.0, step=1.0)
    with col2:
        warehouse_fee = float_input("海外仓入库 / 操作费（元 / 件）", 0.0)
    with col3:
        last_mile_fee = float_input("尾程派送费（元 / 件）", 0.0)
    with col4:
        return_processing_cost = float_input("退货处理成本（元 / 件）", 0.0)
    with col5:
        insurance_loss_cost = float_input("物流保险 / 丢件损耗成本（元 / 件）", 0.0)

with st.container():
    st.subheader("平台与支付费用")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        platform = st.selectbox("平台选择", platform_names, index=0)
    selected_default = platform_defaults[platform]
    with col2:
        platform_fee_rate_percent = float_input("平台佣金率（%）", selected_default["platform_fee_rate"], step=0.1)
        payment_fee_rate_percent = float_input("支付手续费率（%）", selected_default["payment_fee_rate"], step=0.1)
    with col3:
        fixed_fee = float_input("每单固定手续费（元 / 单）", selected_default["fixed_fee"])
        service_fee = float_input("平台服务费（元 / 单）", selected_default["service_fee"])
    with col4:
        tax_rate_percent = float_input("交易税费 / VAT / GST 预估（%）", selected_default["tax_rate"], step=0.1)
        fx_loss_rate_percent = float_input("提现损耗 / 汇损（%）", selected_default["fx_loss_rate"], step=0.1)

with st.container():
    st.subheader("广告费平摊")
    ad_mode = st.selectbox("广告费统计周期", ["不使用广告费", "按每单广告费", "按周广告费平摊", "按月广告费平摊"])
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        ad_cost_per_order = float_input("每单广告费（元 / 单）", 0.0)
    with col2:
        weekly_ad_spend = float_input("周广告费总额（元 / 周）", 0.0)
    with col3:
        weekly_orders = int_input("周订单数（单 / 周）", 1, min_value=0)
    with col4:
        monthly_ad_spend = float_input("月广告费总额（元 / 月）", 0.0)
    with col5:
        monthly_orders = int_input("月订单数（单 / 月）", 1, min_value=0)

with st.container():
    st.subheader("税费、退货与损耗")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        return_rate_percent = float_input("预估退货率（%）", 5.0, step=0.1)
    with col2:
        return_loss_per_return = float_input("退货单次损失成本（元 / 退货单）", 20.0)
    with col3:
        after_sales_loss_rate_percent = float_input("售后补偿 / 退款损耗率（%）", 0.0)
    with col4:
        non_recoverable_platform_fee_rate_percent = float_input("退款不可追回平台费率（%）", 0.0)

with st.container():
    st.subheader("定价与利润目标")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        target_profit_rate_percent = float_input("目标利润率（%）", 30.0, step=0.5)
    with col2:
        target_unit_profit = float_input("目标单件净利润（元）", 20.0, step=1.0)
    with col3:
        pricing_mode = st.selectbox("定价模式", ["根据目标利润率反推售价", "根据目标单件净利润反推售价", "输入售价后计算利润"])
    with col4:
        price_label = "输入售价（USD）" if settlement_currency == "USD" else "输入售价（元）"
        input_selling_price = float_input(price_label, 100.0, step=1.0)
    quantity = int_input("订单数量", 1, min_value=0)

params = {
    "sku": product_name,
    "product_name": product_name,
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
    "platform": platform,
    "platform_fee_rate_percent": platform_fee_rate_percent,
    "payment_fee_rate_percent": payment_fee_rate_percent,
    "fixed_fee": fixed_fee,
    "service_fee": service_fee,
    "tax_rate_percent": tax_rate_percent,
    "fx_loss_rate_percent": fx_loss_rate_percent,
    "ad_mode": ad_mode,
    "ad_cost_per_order": ad_cost_per_order,
    "weekly_ad_spend": weekly_ad_spend,
    "weekly_orders": weekly_orders,
    "monthly_ad_spend": monthly_ad_spend,
    "monthly_orders": monthly_orders,
    "return_rate_percent": return_rate_percent,
    "return_loss_per_return": return_loss_per_return,
    "after_sales_loss_rate_percent": after_sales_loss_rate_percent,
    "non_recoverable_platform_fee_rate_percent": non_recoverable_platform_fee_rate_percent,
    "target_profit_rate_percent": target_profit_rate_percent,
    "target_unit_profit": target_unit_profit,
    "pricing_mode": pricing_mode,
    "input_selling_price": input_selling_price,
    "quantity": quantity,
    "exchange_rate": exchange_rate,
    "settlement_currency": settlement_currency,
}

try:
    result = calculate_single_profit(params)
except ValueError as exc:
    st.error(str(exc))
    st.stop()

st.subheader("结果分析")
if result["error_message"]:
    st.error(result["error_message"])

metric_cols = st.columns(6)
metric_cols[0].metric("建议售价", format_price(result["suggested_price"], settlement_currency, exchange_rate))
metric_cols[1].metric("单件净利润", format_rmb(result["unit_profit"]))
metric_cols[2].metric("实际利润率", format_percent(result["profit_margin"]))
metric_cols[3].metric("保本售价", format_price(result["break_even_price"], settlement_currency, exchange_rate))
metric_cols[4].metric("广告费平摊 / 单", format_rmb(result["ad_cost_per_order"]))
metric_cols[5].metric("批量总利润", format_rmb(result["total_profit"]))

cost_breakdown = pd.DataFrame(
    [
        {"项目": "采购成本", "金额（RMB）": result["purchase_cost"]},
        {"项目": "国内运费", "金额（RMB）": result["domestic_shipping"]},
        {"项目": "包装成本", "金额（RMB）": result["packaging_cost"]},
        {"项目": "人工/贴标成本", "金额（RMB）": result["labor_cost"]},
        {"项目": "其他固定成本", "金额（RMB）": result["other_fixed_cost"]},
        {"项目": "国际运费", "金额（RMB）": result["international_shipping"]},
        {"项目": "海外仓操作费", "金额（RMB）": result["warehouse_fee"]},
        {"项目": "尾程派送费", "金额（RMB）": result["last_mile_fee"]},
        {"项目": "广告费平摊", "金额（RMB）": result["ad_cost_per_order"]},
        {"项目": "退货损耗", "金额（RMB）": result["return_loss_cost"]},
        {"项目": "平台佣金", "金额（RMB）": result["platform_fee"]},
        {"项目": "支付手续费", "金额（RMB）": result["payment_fee"]},
        {"项目": "平台服务费", "金额（RMB）": result["service_fee"]},
        {"项目": "税费", "金额（RMB）": result["tax_cost"]},
        {"项目": "汇损", "金额（RMB）": result["fx_loss"]},
        {"项目": "售后补偿损耗", "金额（RMB）": result["after_sales_loss"] + result["non_recoverable_platform_fee"]},
        {"项目": "总成本", "金额（RMB）": result["actual_total_cost"]},
        {"项目": "单件利润", "金额（RMB）": result["unit_profit"]},
    ]
)
st.dataframe(cost_breakdown, use_container_width=True, hide_index=True, column_config={"金额（RMB）": st.column_config.NumberColumn(format="%.2f")})

for note in result["warning_notes"]:
    if "健康" in note:
        st.success(note)
    elif note != result["error_message"]:
        st.warning(note)

st.subheader("平台价格对比")
st.caption("以下费率是可编辑示例值，保存前请按你的平台后台费率修改。")
presets_df = pd.DataFrame(DEFAULT_PLATFORM_PRESETS)
edited_presets = st.data_editor(
    presets_df,
    hide_index=True,
    use_container_width=True,
    column_config={
        "platform_name": st.column_config.TextColumn("平台"),
        "platform_fee_rate": st.column_config.NumberColumn("平台佣金率（%）", format="%.2f"),
        "payment_fee_rate": st.column_config.NumberColumn("支付手续费率（%）", format="%.2f"),
        "fixed_fee": st.column_config.NumberColumn("固定手续费", format="%.2f"),
        "service_fee": st.column_config.NumberColumn("平台服务费", format="%.2f"),
        "tax_rate": st.column_config.NumberColumn("税费（%）", format="%.2f"),
        "fx_loss_rate": st.column_config.NumberColumn("汇损（%）", format="%.2f"),
    },
)
platform_comparison = calculate_platform_price_comparison(params, edited_presets.to_dict(orient="records"))
st.dataframe(platform_comparison, use_container_width=True, hide_index=True)

st.subheader("批量 Excel 计算")
uploaded_file = st.file_uploader("上传 sample_products.xlsx", type=["xlsx"])
if uploaded_file:
    uploaded_df = pd.read_excel(uploaded_file)
    missing_columns = validate_required_columns(uploaded_df, BATCH_REQUIRED_COLUMNS)
    if missing_columns:
        st.error("Excel 缺少字段：" + "、".join(missing_columns))
    else:
        batch_result = calculate_batch_profit(uploaded_df)
        st.dataframe(batch_result.head(50), use_container_width=True, hide_index=True)
        st.download_button(
            "Download calculated_profit.xlsx",
            data=create_excel_download(batch_result),
            file_name="calculated_profit.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

st.subheader("模板下载")
col1, col2 = st.columns(2)
with col1:
    st.download_button(
        "下载单品计算结果",
        data=create_single_result_workbook(result, cost_breakdown, platform_comparison),
        file_name="single_product_profit_result.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
with col2:
    st.download_button(
        "下载批量商品模板",
        data=create_sample_products_template(),
        file_name="sample_products.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
