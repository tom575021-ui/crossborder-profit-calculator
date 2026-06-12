# 跨境电商利润核算与平台定价计算器

这是一个 Python + Streamlit 项目，用于跨境电商卖家核算单个商品或批量商品的完整成本、广告费平摊、平台费用、支付手续费、退货损耗、汇率、税费和利润率，并根据不同平台费率反推出建议销售价格。

页面语言为中文，默认金额使用 RMB，同时支持 USD 售价输入和汇率折算。所有 Excel 下载都在内存中通过 BytesIO 生成，不依赖本地 outputs 文件夹，不调用外部 API，也不包含登录、支付或数据库功能。

## 功能列表

- 单品成本、物流、平台费、支付费、税费、退货与广告成本核算。
- 按目标利润率、目标单件净利润或输入售价计算利润。
- 广告费支持不使用、每单、按周订单数平摊、按月订单数平摊。
- 展示建议售价、保本售价、单件利润、利润率、广告费平摊和批量总利润。
- 显示成本拆解表和报价建议。
- 提供可编辑的平台价格对比表。
- 支持上传 Excel 批量计算商品利润。
- 支持下载单品计算结果和批量商品模板。

## 单品计算字段说明

基础成本包括采购成本、国内运费、包装成本、质检/贴标/人工成本、其他固定成本和商品重量。

物流成本包括国际运费、海外仓入库/操作费、尾程派送费、退货处理成本、物流保险/丢件损耗成本。

平台费用包括平台佣金率、支付手续费率、每单固定手续费、平台服务费、交易税费/VAT/GST 预估、提现损耗/汇损、退款不可追回平台费率。

定价目标包括目标利润率、目标单件净利润、定价模式、输入售价、订单数量和 RMB/USD 汇率。

## 广告费平摊说明

- 不使用广告费：广告费平摊为 0。
- 按每单广告费：直接使用输入的每单广告费。
- 按周广告费平摊：周广告费总额 / 周订单数。
- 按月广告费平摊：月广告费总额 / 月订单数。

如果周订单数或月订单数小于等于 0，页面会提示错误，避免除以 0。

## 平台价格对比说明

平台对比表会使用同一套商品成本，根据不同平台的示例费率，计算达到相同目标利润率所需的建议售价。

默认平台包括 Shopify、Amazon、eBay、Etsy、TikTok Shop、Temu、Shopee、Lazada、DHgate、AliExpress 和 Custom。默认费率只是可编辑示例，不代表官方实时费率，请根据你的店铺后台实际费率修改。

## 批量 Excel 字段说明

上传 Excel 需要包含以下字段：

```text
sku
product_name
purchase_cost
domestic_shipping
packaging_cost
labor_cost
other_fixed_cost
product_weight_g
international_shipping
warehouse_fee
last_mile_fee
insurance_loss_cost
platform
platform_fee_rate_percent
payment_fee_rate_percent
fixed_fee
service_fee
tax_rate_percent
fx_loss_rate_percent
ad_mode
ad_cost_per_order
weekly_ad_spend
weekly_orders
monthly_ad_spend
monthly_orders
return_rate_percent
return_loss_per_return
after_sales_loss_rate_percent
target_profit_rate_percent
target_unit_profit
pricing_mode
input_selling_price
quantity
exchange_rate
```

批量输出字段包括 sku、product_name、platform、suggested_price、break_even_price、unit_profit、profit_margin、cost_profit_rate、ad_cost_per_order、actual_total_cost、total_revenue、total_cost、total_profit 和 warning_notes。

## 本地运行方法

```powershell
cd "D:\CodexProjects\crossborder-profit-calculator"
python -m venv .venv
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```

## Streamlit Community Cloud 部署方法

1. 上传完整项目到 GitHub。
2. 确保 GitHub 根目录包含：
   - app.py
   - requirements.txt
   - src/calculator.py
   - src/__init__.py
3. 打开 Streamlit Community Cloud。
4. 点击 New app。
5. Repository 选择 `crossborder-profit-calculator`。
6. Branch 选择 main。
7. Main file path 填 `app.py`。
8. 点击 Deploy。

## GitHub 上传说明

如果 GitHub 仓库不存在，需要先手动创建 GitHub 仓库 `crossborder-profit-calculator`。创建后，将本项目根目录中的 app.py、requirements.txt、README.md、.gitignore、src、examples 和 tests 上传到仓库。

建议在 GitHub 中创建分支 `feature/initial-profit-calculator`，提交后打开 Pull Request，标题为 `Create Streamlit Cross-Border Profit Calculator`，确认无误后再合并到 main。

## 常见错误排查

- `ModuleNotFoundError: No module named 'src'`：确认 GitHub 根目录包含 `src/__init__.py` 和 `src/calculator.py`，并且 Streamlit 的 Main file path 是 `app.py`。
- `app.py file does not exist`：确认 `app.py` 位于仓库根目录，不在子文件夹中。
- `requirements.txt` 缺依赖：确认包含 streamlit、pandas、openpyxl、pytest。
- Excel 缺字段：页面会列出缺少的列名，请按模板补齐。
- `StreamlitMixedNumericTypesError`：本项目使用 `float_input` 和 `int_input` 分开处理小数和整数，不要改回混合 number_input。
- GitHub 仓库没有上传 src 文件夹：重新上传完整的 `src/` 目录。
- Streamlit Cloud 没有自动更新：确认 GitHub 最新提交已推送，并在 Streamlit Cloud 中重新部署。
- PR 没有合并到 main，导致线上还是旧代码：合并 Pull Request 后再部署 main 分支。

## 本地测试

```powershell
.venv\Scripts\python.exe -m pytest
```
