---
name: china-convertible-bond-risk-timeline
description: Analyze the risk timeline of a China A-share convertible bond by resolving the bond and underlying stock, locating issuance and subsequent disclosures, and producing a structured report with summary judgment, basic profile, core status, and a detailed chronological risk timeline. Use when Codex needs to assess a specific 可转债 by code or name, rebuild major events from CNINFO or NEEQ disclosures, review distressed or delisted cases, or summarize bond-related risk developments such as coupon payments, rating actions, put/call terms, downward revision, litigation, restructuring, penalties, trading halts, delisting, and maturity.
metadata:
  author: ZongbinTu
  version: "0.2"
  trigger_keywords:
    - 可转债风险时间线
---

# China Convertible Bond Risk Timeline

## Overview

Use this skill to turn scattered bond and stock disclosures into a risk-oriented, date-ordered narrative for one Chinese convertible bond. Favor primary disclosures over market commentary, and make the event chain auditable.

## Inputs

Start with whatever the user provides:

- bond code or bond name
- underlying stock code or stock name
- optional cutoff date
- optional focus such as default risk, maturity risk, redemption, or delisting

If only partial identity is provided, infer cautiously and state the assumption you used.

## Workflow

### 1. Resolve the instrument

Identify the convertible bond and its underlying stock before reading announcements.

- Confirm bond full name, bond code, exchange, issuer, underlying stock code, and underlying stock name.
- After obtaining the bond code, open the Jisilu bond detail page `https://www.jisilu.cn/data/convert_bond_detail/[可转债代码]`.
- Extract the bond start-interest date `起息日` from Jisilu first. Treat this as the primary anchor for disclosure collection.
- Determine the bond issuance date as well. Treat issuance as the first mandatory timeline event even if announcement collection begins earlier.
- If multiple similarly named bonds exist, stop and disambiguate rather than mixing events.

### 2. Build the disclosure source set

Set the initial announcement search window to one month before the bond start-interest date.

Read primary disclosures in this order:

1. Use Jisilu detail data to confirm `起息日` and derive the search start date: `起息日前1个月`.
2. Use the underlying stock on CNINFO for listed-company announcements, starting from that derived date.
   Example page pattern:
   `https://www.cninfo.com.cn/new/disclosure/stock?stockCode=600745&orgId=gssh0600745&sjstsBond=false#latestAnnouncement`
3. If the underlying stock or bond has delisted, supplement with the NEEQ "两网及退市公司" disclosure page.
   Example page pattern:
   `https://www.neeq.com.cn/disclosure/snadc_announcement.html`
4. Use exchange notices, rating reports, bond募集说明书, 募集说明书修订稿, 临时受托管理事务报告, and annual/interim reports when they materially affect the bond.

Prefer official PDFs and announcement pages. Do not rely on secondary summaries when the primary disclosure is available.

### 3. Extract bond-critical events

Capture events that change repayment ability, conversion value, liquidity, or legal status. Include the event date, exact event type, and why it matters to bondholders.

Always check for these categories:

- issuance
- listing and start of conversion period
- conversion price setting and every conversion price adjustment
- downward revision proposal, board/shareholder approval, implementation, or failure
- ratings and rating outlook changes
- coupon payment and accrued interest arrangements
- redemption trigger, redemption notice, forced redemption, and redemption result
- put option trigger, put exercise, resale arrangement, and result
- maturity payment, extension, inability to pay, default, or partial payment
- operating performance, major losses, auditor opinions, going-concern issues, and asset impairment
- regulatory inquiry letters, supervision measures, administrative penalties, case filing, and exchange discipline
- lawsuits, arbitration, guarantee disputes, debt acceleration, or asset freeze
- restructuring, bankruptcy reorganization, pre-restructuring, liquidation, or investor compensation plans
- trading halt, abnormal trading, suspension, resumption, termination of listing, and delisting

If a category has no evidence, omit it from the timeline but do not invent a “none”.

### 4. Add market context to each event

For each risk event, query the bond's closing price and percentage change around that date and place the result under the event entry.

- Use `scripts/fetch_cb_market_context.py`.
- Pass the bond code plus either a date list or an events JSON file.
- Prefer same-day market data.
- If the event date is not a trading day, use the latest prior trading day and label it clearly.
- Treat missing market data as a data gap, not as zero movement.

Suggested command:

```bash
python scripts/fetch_cb_market_context.py --bond-code 123044 --dates 2023-07-14 2024-04-03 --format markdown
```

### 5. Distinguish event date from disclosure date

For each item, separate:

- event date: when the matter happened or took effect
- disclosure date: when the company disclosed it

If only one date is available, label it clearly. When timing is uncertain, say so explicitly.

### 6. Form the risk judgment

Summarize risk in bondholder terms rather than stockholder terms.

Focus on:

- payment capacity
- conversion value and dilution impact
- redemption and put mechanics
- refinancing pressure
- legal and regulatory overhang
- restructuring or delisting path
- whether the bond still has trading, conversion, repayment, or recovery optionality

Do not equate a stock-price rebound with reduced credit risk unless repayment evidence also improves.

## Output rules

Write the final answer in Chinese and keep the event timeline detailed. Use the structure below every time.

### 简要评价

Give a short judgment first:

- overall risk level
- key turning point
- current most important unresolved issue

### 基本资料

Include at minimum:

- 可转债名称
- 可转债代码
- 发行人
- 正股名称
- 正股代码
- 发行时间
- 上市/挂牌情况
- 转股起始时间
- 到期时间

### 核心状态

State the current state succinctly:

- 存续/退市/已兑付/违约/重整中/已摘牌
- 最新转股价或无法确认
- 最新评级或评级缺失
- 最近一次付息/兑付/赎回/回售相关状态
- 交易、转股、清偿、重整等关键限制

### 风险时间线

List events in chronological order. Every entry should include:

- date
- event label
- factual description
- close and pct change for the event date or latest prior trading day
- risk significance to bondholders

Prefer detailed entries such as:

- `2021-06-15 | 转股价下修获股东大会通过 | ... | 收盘价/涨跌幅：132.40 / 5.21% | 提升转股可能性，但也反映股价承压`
- `2024-11-02 | 收到证监会立案告知书 | ... | 收盘价/涨跌幅：87.50 / -8.33%（最近交易日 2024-11-01） | 提高再融资、重整和兑付不确定性`

Use the detailed template in `references/report-template.md`.

## Research guardrails

- Use `起息日前1个月` as the default start point for announcement collection.
- Still include the formal issuance event in the timeline even if the announcement collection window begins one month before `起息日`.
- If Jisilu does not expose `起息日`, fall back to prospectus or issuance documents and state that fallback explicitly.
- Prefer exact event-date行情 for each timeline entry; if the event lands on a non-trading day, annotate that the quote comes from the latest prior trading day.
- Follow the underlying stock disclosures first; many bond events are embedded in stock announcements.
- Switch to NEEQ delisting disclosures when the listed-company channel no longer covers the later stage.
- Separate confirmed facts from inference. Mark inference with wording such as `推测` or `可能`.
- If critical source material cannot be found, say which part is missing and how that limits the conclusion.

## References

Load these files when useful:

- `references/source-checklist.md` for source order, event coverage, and extraction checks
- `references/report-template.md` for the final Chinese report format
- `scripts/fetch_cb_market_context.py` for per-event close and pct change lookup
