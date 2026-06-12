# Crossborder Profit Calculator

一个可在 Streamlit 运行演示的跨境单品利润计算器。当前版本不接入实时汇率，也不抓取外部平台网站；汇率、平台抽成、支付费和成本项都可以手动输入。

## 功能

- 手动录入销售币种、成本币种和结算汇率
- 内置多个平台费用估算模板
- 支持自定义平台抽成、固定费、最低抽成、支付手续费
- 输出单个商品的横向结果表
- 展示单个商品总成本、总利润、售价、利润率
- 支持下载 CSV

## 内置平台预设

- Amazon US - 常见品类
- Amazon US - 电子/电脑
- eBay US - Most categories
- Etsy US - 交易费+支付费
- Walmart Marketplace US - 常见品类
- TikTok Shop US - 通用估算
- Shopify US - Basic 在线支付
- Shopify US - 国际卡估算
- Shopee SEA - 跨境估算
- Lazada SEA - 跨境估算
- AliExpress - 低佣金类目
- AliExpress - 标准类目
- Mercado Libre - 拉美估算
- 自定义平台

这些预设只用于快速估算，不会联网更新。正式报价或上架前，请按实际站点、类目、支付通道和活动政策核对。

## 本地运行

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Streamlit Community Cloud 部署

1. 将本仓库推送到 GitHub。
2. 在 Streamlit Community Cloud 新建应用。
3. Repository 选择这个仓库。
4. Main file path 填写 `app.py`。
5. 部署即可。

## 计算口径

- 销售收入 = 售价 x 手动汇率
- 平台抽成 = max(售价 x 平台抽成比例, 最低抽成) + 平台固定费
- 支付手续费 = 售价 x 支付手续费比例 + 支付固定费
- 总成本 = 采购成本 + 物流/包装 + 税费/清关 + 广告/获客 + 售后预留 + 其他成本 + 平台抽成换算值 + 支付手续费换算值
- 总利润 = 销售收入 - 总成本
- 利润率 = 总利润 / 销售收入

## 测试

```bash
pytest
```
