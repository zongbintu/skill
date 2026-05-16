# Source Checklist

Use this checklist while researching one convertible bond.

## Identity

- Confirm bond name and code.
- Confirm underlying stock name and code.
- Confirm issuer name.
- Open `https://www.jisilu.cn/data/convert_bond_detail/[可转债代码]`.
- Extract the bond `起息日`.
- Confirm issuance date.
- Confirm maturity date and conversion start date if available.

## Primary source order

1. Jisilu bond detail page for `起息日`.
2. Bond prospectus and issuance announcements.
3. CNINFO disclosures under the underlying stock, starting from `起息日前1个月`.
4. Trustee reports, rating reports, exchange notices, and annual/interim reports.
5. NEEQ delisting disclosures if the stock or bond has exited the listed-company channel.

## Event coverage

Check these categories before concluding the timeline is complete:

- issuance and listing
- conversion start
- conversion price initial setting
- conversion price adjustments
- downward revision proposal and implementation
- ratings and rating outlook
- coupon payment
- redemption trigger and execution
- put trigger and execution
- maturity payment or default
- operating losses and audit issues
- inquiry letters, penalties, filing, discipline
- lawsuits, arbitration, freezes, guarantee disputes
- restructuring, bankruptcy, liquidation
- suspension, resumption, delisting, termination

## Market context

- For each retained timeline event, query the convertible bond closing price and `pct_chg`.
- Prefer the event date itself.
- If the event date is not a trading day, use the latest prior trading day and mark that fallback.
- If no trading data is found in range, state that the market quote is missing.

## Extraction rules

- Use `起息日前1个月` as the initial disclosure search window unless the user asks for a wider pre-issuance review.
- Record event date and disclosure date separately when both exist.
- Attach market quote context to each event: `收盘价/涨跌幅`.
- Preserve exact facts first; summarize significance second.
- Prefer bondholder impact language: payment, recovery, conversion value, liquidity, legal priority.
- When multiple announcements concern the same event, keep the decisive milestone and use earlier notices only as context.
- If a later announcement corrects an earlier one, use the corrected fact and note the revision.
