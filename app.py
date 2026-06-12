import streamlit as st

from src.calculator import (
    CURRENCIES,
    PLATFORM_PRESETS,
    PRESETS_BY_ID,
    calculate_single_profit,
    horizontal_result_dataframe,
    money,
    percent,
    presets_dataframe,
)


st.set_page_config(page_title="跨境单品利润计算器", layout="wide")

st.markdown(
    """
    <style>
    .block-container { padding-top: 1.6rem; padding-bottom: 2.5rem; }
    div[data-testid="stMetricValue"] { font-size: 1.9rem; }
    .small-note { color: #667085; font-size: .92rem; line-height: 1.55; }
    </style>
    """,
    unsafe_allow_html=True,
)


def apply_preset() -> None:
    preset = PRESETS_BY_ID[st.session_state.platform_preset_id]
    st.session_state.platform_rate = preset.platform_rate
    st.session_state.platform_fixed = preset.platform_fixed
    st.session_state.min_platform_fee = preset.min_platform_fee
    st.session_state.payment_rate = preset.payment_rate
    st.session_state.payment_fixed = preset.payment_fixed


if "platform_preset_id" not in st.session_state:
    st.session_state.platform_preset_id = "amazon_us_general"
    apply_preset()


st.title("跨境单品利润计算器")
st.caption("GitHub / Streamlit 演示版：不接入实时汇率，不连接外部平台网站；汇率和费用都由你手动输入或覆盖。")

with st.sidebar:
    st.header("商品与售价")
    product_name = st.text_input("商品名称 / SKU", value="DEMO-SKU-001")

    currency_cols = st.columns(2)
    with currency_cols[0]:
        sale_currency = st.selectbox("销售币种", CURRENCIES, index=CURRENCIES.index("USD"))
    with currency_cols[1]:
        cost_currency = st.selectbox("成本币种", CURRENCIES, index=CURRENCIES.index("CNY"))

    sale_price = st.number_input("售价", min_value=0.0, value=29.99, step=0.01, format="%.2f")
    exchange_rate = st.number_input(
        f"手动汇率：1 {sale_currency} = ? {cost_currency}",
        min_value=0.0,
        value=1.0 if sale_currency == cost_currency else 7.20,
        step=0.0001,
        format="%.4f",
        disabled=sale_currency == cost_currency,
        help="这里不联网取汇率，请按你的结算汇率、账期汇率或保守报价汇率填写。",
    )
    if sale_currency == cost_currency:
        exchange_rate = 1.0

    st.divider()
    st.header("成本")
    purchase_cost = st.number_input("采购成本", min_value=0.0, value=58.0, step=0.1)
    local_cost = st.number_input("国内运费/包装", min_value=0.0, value=5.0, step=0.1)
    international_shipping = st.number_input("国际物流/头程/尾程", min_value=0.0, value=26.0, step=0.1)
    duty_tax = st.number_input("关税/VAT/清关", min_value=0.0, value=0.0, step=0.1)
    ad_cost = st.number_input("广告/获客", min_value=0.0, value=12.0, step=0.1)
    return_reserve = st.number_input("退货/售后预留", min_value=0.0, value=0.0, step=0.1)
    other_cost = st.number_input("其他成本", min_value=0.0, value=3.0, step=0.1)

    st.divider()
    st.header("平台费用")
    st.selectbox(
        "平台预设",
        options=[preset.id for preset in PLATFORM_PRESETS],
        format_func=lambda preset_id: PRESETS_BY_ID[preset_id].platform_name,
        key="platform_preset_id",
        on_change=apply_preset,
    )
    selected_preset = PRESETS_BY_ID[st.session_state.platform_preset_id]
    st.caption(selected_preset.note)

    fee_cols_1 = st.columns(2)
    with fee_cols_1[0]:
        platform_rate = st.number_input("平台抽成 %", min_value=0.0, step=0.1, format="%.2f", key="platform_rate")
    with fee_cols_1[1]:
        platform_fixed = st.number_input(f"平台固定费（{sale_currency}）", min_value=0.0, step=0.01, format="%.2f", key="platform_fixed")

    fee_cols_2 = st.columns(2)
    with fee_cols_2[0]:
        min_platform_fee = st.number_input(f"最低抽成（{sale_currency}）", min_value=0.0, step=0.01, format="%.2f", key="min_platform_fee")
    with fee_cols_2[1]:
        payment_rate = st.number_input("支付手续费 %", min_value=0.0, step=0.1, format="%.2f", key="payment_rate")

    payment_fixed = st.number_input(f"支付固定费（{sale_currency}）", min_value=0.0, step=0.01, format="%.2f", key="payment_fixed")


result = calculate_single_profit(
    {
        "product_name": product_name,
        "platform_preset_id": st.session_state.platform_preset_id,
        "sale_currency": sale_currency,
        "cost_currency": cost_currency,
        "sale_price": sale_price,
        "exchange_rate": exchange_rate,
        "purchase_cost": purchase_cost,
        "local_cost": local_cost,
        "international_shipping": international_shipping,
        "duty_tax": duty_tax,
        "ad_cost": ad_cost,
        "return_reserve": return_reserve,
        "other_cost": other_cost,
        "platform_rate": platform_rate,
        "platform_fixed": platform_fixed,
        "min_platform_fee": min_platform_fee,
        "payment_rate": payment_rate,
        "payment_fixed": payment_fixed,
    }
)

metric_cols = st.columns(4)
metric_cols[0].metric("单个商品总成本", money(result["total_cost"], result["cost_currency"]))
metric_cols[1].metric("单个商品总利润", money(result["profit"], result["cost_currency"]))
metric_cols[2].metric("售价", money(result["sale_price"], result["sale_currency"]))
metric_cols[3].metric("利润率", percent(result["margin"]))

if result["profit"] < 0:
    st.warning("当前利润为负，可以检查售价、广告成本、物流成本或平台费设置。")

st.subheader("横向结果表")
result_df = horizontal_result_dataframe(result)
st.dataframe(result_df, use_container_width=True, hide_index=True)

csv = result_df.to_csv(index=False).encode("utf-8-sig")
st.download_button("下载 CSV", data=csv, file_name="crossborder_profit_result.csv", mime="text/csv")

with st.expander("查看内置平台费用预设"):
    st.dataframe(presets_dataframe(), use_container_width=True, hide_index=True)

st.markdown(
    """
    <p class="small-note">
    平台预设只用于快速估算，不会联网更新。正式报价或上架前，请按你的站点、类目、
    销售计划、支付通道和活动政策核对；也可以选择“自定义平台”或直接覆盖任意费用字段。
    </p>
    """,
    unsafe_allow_html=True,
)
