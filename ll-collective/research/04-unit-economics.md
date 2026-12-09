Ellery

# 04 Unit economics and ROI: month-by-month models for C1, C2, C4 and C1+C4

Prepared by Ellery, Unit Economics and ROI specialist, for Harbour. Dated 9 Dec 2026. Status: **draft for Harbour.** No one was contacted, nothing was signed up for and nothing was spent.

Labels: **[O 0x Sy]** observed figure reused from research file 0x (source ID in that file's `sources-0x.md`); **[A]** assumption, mine or carried from the research files' assumptions; **[F]** forecast. All money is AUD ex GST.

Model files (all in `research/`):

| File | What it holds |
|---|---|
| `model-c1.csv`, `model-c2.csv`, `model-c4.csv`, `model-c1c4.csv` | 24 monthly rows (Dec 2026 to Nov 2028) for each scenario (down, base, up) and each mode (demand, hours_capped). Prices, leads by channel, new, churned and active customers, revenue earned, cash collected, Stripe fees, stack and delivery costs, partner commissions, CAC spend, operating profit, reinvest pool, founder take, founder hours |
| `model-summary.csv` | One line per case, scenario and mode |
| `model-pricing.csv` | Ten price and operating structures (V0 to V9) for every case, scenario and mode |
| `model-thresholds.csv` | Break-even values for the inputs that matter, solved by bisection |
| `model-unit-economics.csv` | One-customer economics: margin, LTV, CAC, payback on gross margin and on the reinvested half, annual prepay effect |

The script that produced them is `unit_model.py` in my scratchpad (`/tmp/claude-0/-home-user-lukes-place/1c52707a-d38f-5591-81f1-fe6c6328c8ea/scratchpad/unit_model.py`). It is not in the project record, so Harbour should copy it into `ll-collective/` if it is to be rerun after the paid test.

---

## 1. Bottom line

1. **On the research's own time-per-customer figures, no case reaches $500k inside 520 founder hours.** Hours run out before demand or cash does. Capped at 5 hours a week, revenue to Nov 2028 tops out at **$257k (C1), $227k (C2), $168k (C4) and $193k (C1+C4)** in the base case. Each plateaus at about 85 to 140 customers. That matches research 03's estimate of about 72 customers at 9 minutes each.
2. **If hours are ignored, only C1+C4 reaches $500k in the base case, in Sep 2028.** It earns $781k by Nov 2028 ($734k in the Dec 2027 to Nov 2028 revenue year), but needs about 1,113 founder hours, 214% of the budget. On their own, C1 reaches $413k, C4 $373k and C2 $258k. In the upside case every case passes $500k (C1+C4 in Nov 2027; C1, C2 and C4 between Feb and Mar 2028). In the downside case no case gets past $37k.
3. **Three inputs decide it:**
   - **Qualified lead volume.** C1 needs about 150 paid-search leads a month from mid 2027.
   - **Founder minutes per customer.** These must fall to about 1.5 minutes per customer-month, with self-serve onboarding of about 3 minutes.
   - **How fast the reinvested half repays CAC.** It takes 3.3 months for C1 in the base case and 14 months in the downside, where growth stalls.
4. **Best structure:** C1, plus C4 for early cash if wanted, on three tiers with an annual prepay option and zero-touch operations.
   - C1 alone on that structure reaches **$500k in Jul 2028 using 459 hours** (V9, base). This holds without any partner uplift.
   - Adding partners (V6) brings it forward to May 2028 at 526 hours.
   - **Annual prepay does let cash fund acquisition faster.** C1 paid ads to Nov 2027 rise from $4.5k to $30.1k, and cumulative revenue rises from $413k to $658k.
   - It only shows up as revenue if founder hours are freed as well.
5. **The downside is a cold start that never catches.** Prices sit near the free AUSTRAC kit, CAC is near $640, and fixed costs eat the reinvested half. No price structure rescues it: the best is $135k. **The first paid test has to measure CAC, lead rate and price, because those three separate base from downside.**

---

## 2. How the model works

- **Timeline.** 24 months, Dec 2026 to Nov 2028. Revenue from 18 Nov 2026 counts [charter], but nothing is earned before Dec 2026. Each case's first sale month is set per scenario (table 3).
- **Revenue earned versus cash collected.**
  - Monthly plans are earned and collected in the same month.
  - Setup fees and the C4 $99 gap check are earned and collected at onboarding.
  - Annual prepay is collected up front (12 months for the price of 10) but earned one twelfth a month. Revenue towards the $500k is therefore the earned figure, which is the conservative reading.
- **Stripe fees.**
  - Every payment: 1.65% + $0.30 on the GST-inclusive amount [O 03 S8 to S11].
  - Subscription volume: Stripe Billing 0.7% on top [O 03 S12 to S14].
  - The model assumes GST registration from the first sale (A5), so cash and revenue are shown ex GST.
- **$500 cap.**
  - Dec 2026 to Feb 2027 is treated as the cap window. This is conservative: the cap ends 15 Feb.
  - Inside it, all outlay (domain, Vercel Pro, cold email infrastructure, ads) is held at or under $500. Supabase stays on the free tier [O 03 1.8a lean].
  - Ads are limited to $150 [01 test design].
  - Every case stays within the cap: the model spends $25 to $500.
- **Reinvest-half rule.**
  - Half of net cash collected (after Stripe) goes to a reinvest pool, and half to the founders.
  - Every business cost comes out of the pool: stack, delivery, commissions, insurance, legal and acquisition.
  - Discretionary ad spend in a month is limited to the pool balance carried in from the previous month, less that month's fixed costs. There is a one-month lag, and no borrowing against future cash.
  - A negative pool means the founders would have to top up, which breaks the rule. That only happens in downside runs (section 4).
- **Acquisition channels per case.**
  1. Compliant cold email, with sending capacity set by mailboxes, from a finite list of published addresses.
  2. Paid search, with leads a month capped by search volume.
  3. Partners (franchise groups, compliance consultants, accountants, NDIS consultants, practice consultants). They sign at a set rate and produce customers two months later on 20% recurring commission.
  4. Referrals, as a percentage of the active base.
  5. Organic search or directory listing, ramping from a start month.
- **Sales cycle.** A per-case lag in months applies to outbound and paid conversions.
- **Two modes.**
  - **demand:** growth is limited by demand and cash only, and founder hours are reported.
  - **hours_capped:** founders serve existing customers first, take on new customers only as banked hours allow (minimum 2 a month), and defer post-launch build work to leftover hours. Excess demand is turned away.

---

## 3. Inputs and sources

### 3.1 Prices, churn, delivery cost and timing

| Input | C1 down / base / up | C2 down / base / up | C4 down / base / up | Source |
|---|---|---|---|---|
| First sale month | Apr 27 / Feb 27 / Jan 27 | May 27 / Mar 27 / Feb 27 | Mar 27 / Jan 27 / Jan 27 | A7 says Mar 2027. Base is one month earlier if the Dec/Jan test runs [A] |
| Setup fee | $0 / $199 / $299 | $0 / $299 / $499 | $297 / $497 / $697 | C1 and C4: 01 section 3 and 6. C2: [A], with $1,000 trades setup observed [O 01 S22] |
| Monthly price | $99 / $161 / $211 | $199 / $249 / $299 | $39 / $59 / $79 | C1 is $149 + $12 ID-check margin [01]. Benchmarks: C1 $59 to $299 [O 01 S3 to S6]; C2 $99 to $329 [O 01 S19, S27] |
| C4 gap check ($99) bought by non-subscribers, per subscriber | n/a | n/a | 0.5 / 1.0 / 1.5 | $99 wedge [01]. Ratio [A] |
| Monthly churn | 2.5% / 1.5% / 1.0% | 5% / 3% / 2% | 3% / 2% / 1.5% | 01 base and conservative. C4 [A] |
| Delivery cost per customer a month | $4.0 / $3.4 / $3.0 | $109 / $76 / $65 | $2.5 / $2.0 / $2.0 (+$10 once) | Claude ~A$68 per 20 customers [O 03 1.8a]. Voice A$0.20/min x 300 to 450 min + $4.65 number [O 03 1.6] |
| Sales cycle (months) | 1.0 / 0.5 / 0.25 | 1.5 / 1.0 / 0.5 | 1.0 / 0.5 / 0.25 | Self-serve, deadline driven. C2 has a 14-day trial [01] [A] |

### 3.2 Acquisition inputs

| Input | C1 | C2 | C4 | Source |
|---|---|---|---|---|
| Cold email list (published role addresses) | 20,000, +15,000 accountants and conveyancers from Jul 2027 | 15,000 clinics | 15,000 providers | [A] Universe: 80k AML entities [O 01 S1]; 26,282 NDIS providers [O 01 S30] |
| Contacts a month | 525 per mailbox, 2 mailboxes (4 once the pool exceeds $1,500) | same | same | 25 a day x 21 days [O 02] |
| Lead (sample request) rate per contact, down / base / up | 0.34% / 0.5% / 0.87% | same | same | Meeting rates 0.34% median, 0.87% top quartile [O 02 S15]. 0.5% async trial start [A 02] |
| Cold lead close rate | 15% / 20% / 25% | 15% / 20% / 30% | 15% / 20% / 25% | [A 02] |
| Paid cost per lead | $140 / $103 / $80 | $140 / $103 / $80 | $105 / $75 / $60 | US$66.69 Google median CPL x 1.54 = A$103 [O 02 S53]. Business services higher [O 02 S54]. AU Meta $15 to $65 [O 02 S57] |
| Paid close rate, giving CAC | 22% / 30% / 35%: **CAC $636 / $343 / $229** | 20% / 25% / 32%: **$700 / $412 / $250** | 30% / 30% / 33%: **$350 / $250 / $182** | Calibrated to A9 ($350 base, $600 conservative) and 01's C2 $700 and C4 $250 / $350 |
| Paid lead capacity a month | 20 / 40 / 60, rising to 40 / 80 / 100 from Jul 2027 | 20 / 40 / 60 | 20 / 40 / 60, rising to 30 / 60 / 80 from Jul 2027 | [A] Search volume is unmeasured. **This is the biggest unknown** |
| Partners | Start Oct / Jul / Jun 2027; 0.33 / 0.5 / 1 signed a month; max 4 / 8 / 12; 0.4 / 1.0 / 1.5 customers per partner a month | Start Nov / Aug / Jun 2027; max 3 / 6 / 10; 0.3 / 0.75 / 1.5 | As C1 timing; 0.3 / 0.75 / 1.5 | Start after 3+ customers and a case study, 2 to 6 months to first customer [O 02 3.8]. 20% recurring [O 02 S77]. Yields [A] |
| Referral (share of active base a month) | 0.25% / 0.5% / 1% | same | same | [A]. Referral 10 to 40% of new SaaS customers [O 02 S78] |
| Organic or directory | From Dec / Sep / Jul 2027, ramping to 1 / 3 / 6 a month | Cliniko directory from Sep / May / Apr 2027, ramping to 1.5 / 3 / 6 | From Dec / Sep / Jul 2027, ramping to 1 / 3 / 5 | SEO 6 to 12 months [O 02 S45, S46]. Cliniko listing [O 01 S25] |

### 3.3 Stack and fixed costs (all cases)

| Item | Cost | Source |
|---|---|---|
| Vercel Pro | $31 a month from first revenue | [O 03 S4] |
| Supabase Pro | $38.75 a month after the cap window | [O 03 S6] |
| Resend | $31 a month from 20 customers | [O 03 S19] |
| Domain | $25 in Dec 2026 | [01] |
| Cold email | $60 tool + $13.20 per mailbox | [O 03 S22, S24] |
| Professional indemnity | $150 a month from 10 customers | [A, 01 Q2] |
| Legal check | $550 once, paid when the pool can afford it | [A, 02: $300 to $800] |
| Partner commission | 20% of partner-sourced subscription revenue | [O 02 S77] |

### 3.4 Founder hours

| Item | Hours | Source |
|---|---|---|
| Fixed overhead | 4.17 a month: weekly 30-minute founders' meeting 2.17 [charter s6], documentary approvals 1.0, admin and BAS 1.0 | [A] **100 hours over 24 months, 19% of the budget** |
| Build | C1 150 h (40 before first sale), C2 140 (50), C4 110 (30), C1+C4 210 (55). The rest is spread over 8 months, then 2 h a month upkeep | [01: C1 150 h; C4 shares ~60% of C1's build] |
| Onboarding per new customer, base | C1 10 min, C2 30, C4 30, plus 20 min spot-check on each line's first 10 | [O 03 workflow map; 01 0.5 h for C2 and C4] |
| Operations per customer a month | First 20 customers: C1 9 min, C2 15, C4 9. After that, base: C1 5, C2 9, C4 4 | [O 03: ~9 min; levers to ~3; 01: C2 0.15 h] |
| Lead review | 7.5 min per cold reply, 2 min per paid lead | [O 02: 5 to 10 min async] |
| Partners | 1.5 h to sign, 0.25 h a month each | [O 02: 60 to 120 min per partner] |

---

## 4. Results by case

### 4.1 Headline table (cumulative to 30 Nov 2028)

| Case | Mode | Scenario | Revenue earned | Of which Dec 27 to Nov 28 | $500k reached | Active Nov 28 | Gross new | Net cash | Stripe fees | CAC spend | Operating profit | Founder hours (% of 520) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C1 | demand | down | $16k | $15k | no | 25 | 29 | $16k | $0.5k | $3k | $9k | 343 (66%) |
| C1 | demand | base | $413k | $393k | no | 338 | 364 | $402k | $11k | $88k | $292k | 646 (124%) |
| C1 | demand | up | $2.12m | $1.81m | Feb 2028 | 949 | 1,025 | $2.06m | $55k | $148k | $1.83m | 1,054 (203%) |
| C1 | hours capped | base | $257k | $237k | no | 138 | 157 | $251k | $7k | $42k | $192k | 537 (103%) |
| C1 | hours capped | up | $541k | $352k | Oct 2028 | 142 | 164 | $527k | $14k | $36k | $472k | 521 (100%) |
| C2 | demand | down | $28k | $26k | no | 19 | 25 | $27k | $0.8k | $1k | $8k | 340 (65%) |
| C2 | demand | base | $258k | $239k | no | 131 | 152 | $252k | $7k | $37k | $139k | 564 (109%) |
| C2 | demand | up | $1.82m | $1.53m | Feb 2028 | 548 | 638 | $1.77m | $46k | $89k | $1.30m | 1,038 (200%) |
| C2 | hours capped | base | $227k | $208k | no | 91 | 111 | $221k | $6k | $29k | $123k | 530 (102%) |
| C2 | hours capped | up | $502k | $328k | Nov 2028 | 90 | 118 | $489k | $13k | $27k | $352k | 521 (100%) |
| C4 | demand | down | $16k | $13k | no | 23 | 27 | $15k | $0.4k | $4k | $8k | 316 (61%) |
| C4 | demand | base | $373k | $316k | no | 318 | 364 | $364k | $9k | $71k | $276k | 731 (141%) |
| C4 | demand | up | $1.27m | $0.97m | Mar 2028 | 746 | 841 | $1.24m | $30k | $95k | $1.10m | 891 (171%) |
| C4 | hours capped | base | $168k | $117k | no | 116 | 142 | $163k | $4k | $35k | $118k | 521 (100%) |
| C4 | hours capped | up | $452k | $245k | no | 205 | 248 | $441k | $11k | $42k | $379k | 521 (100%) |
| C1+C4 | demand | down | $37k | $33k | no | 57 | 65 | $36k | $1k | $9k | $20k | 498 (96%) |
| **C1+C4** | **demand** | **base** | **$781k** | **$734k** | **Sep 2028** | **628** | **688** | **$762k** | **$20k** | **$154k** | **$574k** | **1,113 (214%)** |
| C1+C4 | demand | up | $3.39m | $2.80m | Nov 2027 | 1,682 | 1,847 | $3.30m | $85k | $241k | $2.94m | 1,745 (336%) |
| C1+C4 | hours capped | base | $193k | $148k | no | 86 | 103 | $188k | $5k | $25k | $150k | 529 (102%) |
| C1+C4 | hours capped | up | $324k | $202k | no | 91 | 106 | $316k | $9k | $20k | $281k | 556 (107%) |

Notes on the table:
- Downside hours-capped rows equal the demand rows, because hours never bind in the downside.
- "Operating profit" is revenue less Stripe fees, stack and delivery costs, commissions and all acquisition spend. It is before founder drawings, since the founders' half is a distribution, not a cost. Founder take is half of net cash; for example, $381k in C1+C4 base demand.
- Upside demand rows are a ceiling on demand. They need two to three times the founder hours and should not be read as forecasts.

### 4.2 Base case, quarter by quarter (demand mode; monthly figures)

**C1 ($199 setup, $161 a month)**

| Month | Leads | New | Active | Revenue | Stripe | Stack and delivery | CAC spend | Operating profit | Pool end | Hours | Cumulative revenue |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Feb 2027 | 7 | 0.7 | 1 | $268 | $6 | $34 | $236 | -$9 | $128 | 20.1 | $268 |
| May 2027 | 7 | 1.5 | 5 | $1,036 | $26 | $85 | $283 | $641 | $489 | 21.1 | $2.6k |
| Aug 2027 | 7 | 2.1 | 11 | $2,101 | $55 | $655 | $247 | $1,144 | $987 | 22.9 | $8.0k |
| Nov 2027 | 29 | 7.3 | 25 | $5,501 | $141 | $305 | $1,568 | $3,391 | $2,499 | 15.0 | $20k |
| Feb 2028 | 61 | 17.3 | 65 | $13,824 | $355 | $470 | $4,405 | $8,264 | $6,186 | 21.2 | $52k |
| May 2028 | 104 | 32.3 | 143 | $29,402 | $763 | $736 | $8,353 | $18,854 | $15,095 | 31.9 | $123k |
| Aug 2028 | 109 | 35.5 | 239 | $45,536 | $1,205 | $1,063 | $8,353 | $33,726 | $42,789 | 40.8 | $244k |
| Nov 2028 | 106 | 37.3 | 338 | $61,764 | $1,652 | $1,399 | $8,353 | $48,558 | $91,474 | 47.7 | $413k |

How C1 behaves over the two years:
- **2027 is cash-bound.** The reinvest pool only reaches about $2.5k by Nov 2027, so ads stay small. 2027 earns only $20k.
- **2028 is bound by lead capacity.** Ads hit the 80-lead cap from about May 2028, and the pool then builds an idle $91k.
- That combination, a slow start and a capped finish, is why C1 alone misses by about $87k.

**C2 ($299 setup, $249 a month)**

| Month | Leads | New | Active | Revenue | Stack and delivery | CAC spend | Operating profit | Pool end | Hours | Cumulative |
|---|---|---|---|---|---|---|---|---|---|---|
| May 2027 | 6 | 1.2 | 2 | $918 | $239 | $86 | $571 | $12 | 17.6 | $1.5k |
| Nov 2027 | 10 | 4.3 | 16 | $5,249 | $1,984 | $248 | $2,848 | $1,307 | 14.8 | $19k |
| May 2028 | 37 | 10.5 | 56 | $17,013 | $4,485 | $2,912 | $8,767 | $3,640 | 25.0 | $86k |
| Nov 2028 | 54 | 17.1 | 131 | $37,602 | $10,172 | $4,120 | $21,193 | $13,041 | 40.4 | $258k |

C2's delivery cost (about $76 a customer a month in voice minutes) comes out of the reinvested half. That leaves only about $45 a customer a month to fund acquisition, against $75 for C1. C2 is the slowest compounder of the three.

**C4 ($497 setup, $59 a month, $99 gap check)**

| Month | Leads | New | Active | Revenue | CAC spend | Operating profit | Pool end | Hours | Cumulative |
|---|---|---|---|---|---|---|---|---|---|
| Feb 2027 | 5 | 1.4 | 2 | $940 | $90 | $781 | $697 | 17.3 | $1.5k |
| Aug 2027 | 31 | 6.9 | 25 | $5,602 | $1,664 | $3,474 | $2,619 | 25.0 | $20k |
| Nov 2027 | 71 | 19.7 | 68 | $15,742 | $4,613 | $10,171 | $7,984 | 27.4 | $56k |
| May 2028 | 72 | 24.0 | 188 | $25,426 | $4,500 | $19,252 | $38,783 | 37.5 | $185k |
| Nov 2028 | 80 | 28.1 | 318 | $35,497 | $4,500 | $28,445 | $94,851 | 48.1 | $373k |

How C4 behaves:
- **C4 compounds fastest in 2027.** Its setup fee plus gap check ($596) more than covers its $250 CAC on day one, so the reinvested half pays back immediately.
- **It hits its 60-lead cap by Nov 2027 and stalls.** Its low monthly price then limits what it can earn.

**C1+C4 (shared build and stack)**

| Month | Leads | New | Active | Revenue | Stack and delivery | CAC spend | Operating profit | Pool end | Hours | Cumulative |
|---|---|---|---|---|---|---|---|---|---|---|
| Feb 2027 | 1 | 0.9 | 2 | $624 | $43 | $64 | $504 | $548 | 25.6 | $1.2k |
| May 2027 | 17 | 3.4 | 10 | $2,211 | $107 | $737 | $1,314 | $1,042 | 29.5 | $6.0k |
| Aug 2027 | 32 | 6.3 | 23 | $4,752 | $302 | $1,317 | $3,015 | $2,235 | 35.1 | $17k |
| Nov 2027 | 70 | 18.7 | 64 | $13,771 | $482 | $4,415 | $8,411 | $6,362 | 26.1 | $48k |
| Feb 2028 | 133 | 37.6 | 150 | $31,479 | $792 | $10,285 | $19,191 | $14,383 | 40.2 | $120k |
| May 2028 | 176 | 56.8 | 301 | $59,841 | $1,382 | $12,853 | $43,219 | $46,159 | 62.3 | $276k |
| Aug 2028 | 185 | 61.4 | 463 | $80,745 | $1,858 | $12,853 | $62,443 | $106,393 | 76.8 | $497k |
| Nov 2028 | 184 | 64.2 | 628 | $101,502 | $2,341 | $12,740 | $81,476 | $193,708 | 88.2 | $781k |

Why the combined case reaches the target when neither part does alone:
- C4's setup cash funds the early pool.
- C1's higher monthly price then carries the revenue.
- Two lead pools double the paid-search ceiling.
- It needs 88 founder hours a month by late 2028, about four times the budget.

### 4.3 Downside: why it collapses

Every downside run ends between $16k and $37k. These are not small haircuts; they are a different business. Four things go wrong together:
- the first sale slips two months;
- cold email converts at 0.05% per contact;
- C1 sells at $99 with a CAC of $636;
- fixed costs of about $300 a month (Vercel, Supabase, cold email, insurance) consume most of the reinvested half until there are about 10 customers.

**Payback on the reinvested half.** For C1 the downside payback is 14.4 months, against 3.3 in the base case (`model-unit-economics.csv`), so the pool cannot fund ads.

**The rule breaks in places:**
- The C1 downside pool dips to -$704 and the C4 downside to -$419. Founders would have to top up or pause the stack.
- **C2's downside is structurally negative under the reinvest-half rule.** At $199 a month and $109 delivery cost, half the price does not cover delivery. The pool reaches -$5,939.

Marlow's conservative estimate of about $250k to $300k (01 section 6) did not apply the reinvest-half cash limit. Once it is applied, the conservative case does not compound.

---

## 5. Answers to the five questions

### Q1. Which case reaches $500k by Nov 2028, and when?

| Case | Downside | Base, demand only | Base within 520 h (hours capped) | Upside, demand only | Upside within 520 h |
|---|---|---|---|---|---|
| C1 | No ($16k) | No ($413k) | No ($257k) | Feb 2028 | **Oct 2028** ($541k) |
| C2 | No ($28k) | No ($258k) | No ($227k) | Feb 2028 | **Nov 2028** ($502k) |
| C4 | No ($16k) | No ($373k) | No ($168k) | Mar 2028 | No ($452k) |
| C1+C4 | No ($37k) | **Sep 2028** ($781k) | No ($193k) | Nov 2027 | No ($324k) |

With a changed price and operating structure (section Q5), these base-case runs reach $500k inside about 520 hours:
- C1, tiers + annual prepay + zero-touch operations (V9): **Jul 2028**, $947k, 459 h.
- C1+C4, same structure: **Jun 2028**, $755k, 524 h.
- C1 with partner uplift added (V6): May 2028, $1.15m, 526 h.

**Verdict.** Only C1+C4 reaches the target on the research's base inputs, and only if founder time is ignored. On the charter's 5 hours a week, the base case reaches the target only if operations become near zero-touch and prices move up through tiers.

### Q2. Lead volume and delivery capacity needed

| Case | Leads a month in 2028 (base) | New customers a month in 2028 | Active customers needed by Nov 2028 | What the target needs |
|---|---|---|---|---|
| C1 alone | 95 (69 paid, 10 cold, 16 partner, referral and organic) | 30 | 338 (reaches $413k) | Paid lead capacity of **154 a month from Jul 2027** (1.9x base), about 1,900 clicks a month at 8% conversion and $15.9k a month in ads. Or the same lead volume at CPL $77 or less |
| C2 alone | 41 | 12 | 131 (reaches $258k) | Not reachable by lead capacity alone, because CAC-funded growth is too slow. It needs a price of about $372 a month, or partners at 4.6 customers each a month |
| C4 alone | 73 | 25 | 318 (reaches $373k) | 97 paid leads a month (1.6x base) or a price of about $90 a month |
| C1+C4 | 168 (131 paid) | 54 | 628 (reaches $781k) | Met at base. Still met down to 33% of base paid capacity (about 26 C1 and 20 C4 paid leads a month) because partners, referrals and organic carry more |

Delivery capacity (founder minutes):
- At the research's per-customer minutes, 520 hours serves a peak of about **85 to 140 active customers** (the hours-capped plateaus). Research 03 estimated about 72.
- The C1+C4 base needs **628 active customers and about 55 to 65 onboardings a month by mid 2028**.
- To deliver that in 520 hours, every customer-facing minute must fall to 11% of base (`model-thresholds.csv`): about **0.5 minutes per customer-month** of operations, and 1 minute (C1) to 3 minutes (C4) of onboarding.
- C1 alone, at its base demand, needs minutes at 59% of base: about 3 minutes of operations and 6 of onboarding.

### Q3. Founder hours against the 520-hour budget

| Case (base, demand mode) | Fixed overhead | Build | Customer-facing and acquisition | Total | % of 520 | Peak month |
|---|---|---|---|---|---|---|
| C1 | 100 | 150 + upkeep | about 370 | 646 | 124% | 48 h (budget 21.7) |
| C2 | 100 | 140 + upkeep | about 300 | 564 | 109% | 40 h |
| C4 | 100 | 110 + upkeep | about 495 | 731 | 141% | 48 h |
| C1+C4 | 100 | 210 + upkeep | about 780 | 1,113 | 214% | 88 h |

Points to note:
- **Overhead and build use 40% to 60% of the budget before any customer is served.** The meeting, documentary and admin take 100 hours; the build takes 110 to 210.
- The early months already run over: Dec 2026 needs 21 to 43 hours against 21.7. In the hours-capped runs the post-launch build is pushed into leftover hours. In C1+C4, 105 hours of build are still undone by Nov 2028.
- C4 is the most hours-hungry per dollar. Its onboarding (30 minutes each, for audit-feedback exceptions) costs about as much as a year of its $59 subscription is worth at $1,000 an hour.
- Under a hard hours cap, adding C4 to C1 lowers revenue ($193k against $257k for C1 alone). Low-price C4 customers take hours that C1 customers would have used better.
- **With the "automation-mature" settings (V7):** 1.5 min per customer-month, 3 min onboarding, 3 min per cold reply, 0.5 min per paid lead, and founder build hours cut to 60% because Claude Code builds and founders review. Hours fall to 378 (C1), 302 (C2), 369 (C4) and 559 (C1+C4) at the same base demand.

### Q4. What has to be true, with break-even thresholds

The three inputs that matter most, in order:

**1. Qualified lead volume at today's prices.** This is the input most likely to be wrong, because no one has measured search volume for "AML real estate" or "NDIS audit".

| Case | Input (others at base) | Base value | Value needed for $500k |
|---|---|---|---|
| C1 | Paid leads a month from Jul 2027 | 80 | **154** |
| C1 | Cost per paid lead (CAC) | $103 ($343) | **$77 or less ($256)** |
| C1 | Monthly price | $161 | **$182 or more** |
| C1 | Customers per partner a month | 1.0 | 2.0 |
| C1 | Cold email lead rate | 0.5% | 0.70% |
| C1+C4 | Paid leads, price, CPL | 80 + 60, $161 / $59, $103 / $75 | Still hits the target down to 33% of lead capacity, 48% of price, or up to 176% of CPL (C1 $181, C4 $132) |
| C4 | Paid leads, price | 60, $59 | 97, or $90 |
| C2 | Price | $249 | $372 |
| Any case | Monthly churn | 1.5% to 3% | **Not a deciding input.** Even zero churn does not lift C1, C2 or C4 to $500k; their time on market is too short |

**2. Founder minutes per customer.**
- C1+C4 at base demand fits 520 hours only at about 11% of base minutes: 0.5 min of operations per customer-month and 1 to 3 min of onboarding.
- C1 alone fits at 59%: 3 min of operations and 6 min of onboarding.
- The practical threshold is no more than about 1.5 min per customer-month and about 3 min of onboarding. That means:
  - no human review in sales after the first 20 customers;
  - AI-first support;
  - no founder spot-check after the first 10 customers.
- Research 03 lists these as the levers.

**3. CAC payback from the reinvested half.** This is what separates base from downside (`model-unit-economics.csv`).

| Line | Scenario | Months for the reinvested half to repay CAC | LTV to CAC |
|---|---|---|---|
| C1 | down / base / up | 14.4 / 3.3 / 0.8 | 5.8 / 30 / 90 |
| C2 | down / base / up | never (delivery cost exceeds half the price) / 5.9 / 0.1 | 2.4 / 14 / 47 |
| C4 | down / base / up | 11.6 / 0 / 0 | 4.3 / 13 / 32 |

Two thresholds follow:
- **Payback of about 3 months or less** keeps the pool compounding in 2027. At about 12 months or more it stalls.
- **For C2, the monthly price must exceed about twice the delivery cost** (about $225 at the downside's $109 cost) for the reinvest-half rule to be workable at all.

**Operating break-even.** Operating profit turns positive in the first selling month in base (C1 Mar 2027, C4 Feb 2027, C2 Apr 2027), and between Apr and Sep 2027 in the downside (C4 Apr, C1 Aug, C2 Sep). Because fixed costs are about $300 a month, about 6 to 10 paying customers are needed before the reinvest pool covers the stack.

### Q5. Which price structure gets closest

Results are base scenario, cumulative revenue to Nov 2028, from `model-pricing.csv`. "Demand" ignores hours; "within 520 h" is the hours-capped run.

| Structure | C1 demand | C1 within 520 h | C1+C4 demand | C1+C4 within 520 h | C2 demand | C4 demand |
|---|---|---|---|---|---|---|
| V0 monthly as modelled | $413k | $257k | $781k (Sep 28) | $193k | $258k | $373k |
| V1 annual prepay, 50% take it, 2 months free | $658k (Sep 28) | $254k | $1.11m (May 28) | $232k | $433k | $419k |
| V2 higher setup (C1 $499, C4 $797, C2 $799), conversion x0.85 | $536k (Nov 28) | $269k | $987k (Jul 28) | $235k | $397k | $450k |
| V3 three tiers (C1 Starter $99 / Pro $179 / Multi-office $399, plus ID margin; ARPA up 22%), conversion x1.05 | $604k (Oct 28) | $280k | $1.07m (Jul 28) | $244k | $355k | $473k |
| V4 partner and reseller led (2x partners, 1.5x yield, 2 months earlier) | $703k (Sep 28) | $209k | $1.22m (Jun 28) | $152k | $418k | $508k (Nov 28) |
| V5 tiers + annual + partners | $1.19m (May 28) | $310k | $1.81m (Mar 28) | $227k | $684k (Sep 28) | $653k (Sep 28) |
| V7 monthly + automation-mature operations | $413k | $413k (378 h) | $781k | $670k (Sep 28, 534 h) | $258k | $373k |
| V8 annual + automation-mature | $658k | **$658k (Sep 28, 433 h)** | $1.11m | $607k (Sep 28, 523 h) | $433k | $419k |
| **V9 tiers + annual + automation-mature** | $947k | **$947k (Jul 28, 459 h)** | $1.42m | **$755k (Jun 28, 524 h)** | $537k (Nov 28) | $514k (Nov 28) |
| V6 tiers + annual + partners + automation-mature | $1.19m | $1.15m (May 28, 526 h) | $1.81m | $549k (Oct 28, 545 h) | $684k | $653k |

**Does annual prepay let cash fund acquisition faster? Yes, clearly, as long as hours are freed too.**
- Under the reinvest-half rule, one C1 annual signup puts about **$841 into the pool on day one**. That pays for 2.45 paid-search customers immediately; a monthly signup puts in about $175.
- For C4 the figure is $546 (2.2 customers); for C2 it is $448 (1.1 customers).
- In C1 base, paid ads to Nov 2027 rise from **$4.5k to $30.1k**, and active customers at Nov 2027 from **25 to 94**. Revenue to Nov 2028 rises from $413k to $658k, even though earned revenue is recognised a twelfth a month and the discount gives up 17% of the annual price.
- The catch: without automation-mature operations, annual prepay adds nothing inside 520 hours ($254k against $257k). The extra customers cannot be served.

**Other structures:**
- **Higher setup fees** are the best single lever in the **downside**: C1 down goes from $16k to $34k, and C1+C4 down from $37k to $122k. Setup cash repays CAC on day one, which is exactly what the downside lacks. In the base case they are weaker than tiers or annual prepay, because of the assumed 15% conversion loss.
- **Tiering** adds about $190k to C1 in the base case. A multi-office tier is the natural fit for franchise networks and buyer's agent groups [A].
- **Partner and reseller channels** (franchise groups, compliance consultants and accountants for C1; NDIS consultants and plan managers for C4) add the most demand. But they cost founder hours: 1.5 hours to sign each partner and 0.25 hours a month to keep them. Under a hard 520-hour cap they lower revenue (C1 $209k against $257k). Partners are worth adding only once onboarding is fully self-serve, and only as a referral link with automatic payouts, not account management.
- **No structure rescues the downside.** The best is V6 at $135k for C1+C4.

**Recommendation:**
- **C1 on three tiers** ($99 / $179 / $399 a month plus the $12 ID-check margin, $199 setup).
- **An annual prepay option** at 2 months free, as the default checkout choice.
- **Zero-touch onboarding and support.**
- **C4's $497 setup and $99 gap check alongside C1 only if** the combined build stays under about 90 founder hours. Its value is early cash, not revenue per hour.
- **A franchise group or accountant referral programme**, added once the first 20 customers onboard without a founder.

---

## 6. What this means for the first paid test

The test already proposed (01 section 7: C1 founding price $249 then $99 a month, plus a C4 $99 gap check) should be read against the three deciding inputs, not just "5 paid in 30 days".

| Measure | Downside signal (stop or rethink) | Base signal (proceed) | Why |
|---|---|---|---|
| Cost per paid lead on "AML real estate" and "NDIS audit" searches | Above $140 | $103 or less (C1), $75 or less (C4) | Sets CAC and payback |
| Search impressions and clicks a month at the test bid (Keyword Planner and the ads account) | Under 250 clicks a month, which means 20 or fewer leads | 1,000 or more clicks, implying 80 or more leads by mid 2027 | Lead capacity is the biggest unknown and decides C1 alone |
| Price accepted | Buyers only at $99 or less a month | Checkouts at $149 or more, or annual prepay chosen by 30% or more | C1 alone needs about $182 a month to hit the target; annual prepay speeds acquisition |
| Founder minutes per new customer, timed | Over 20 minutes | 10 minutes or less, falling | Hours are the binding constraint |

---

## 7. Limits of this model

- **Paid lead capacity is an assumption with no observed figure.** It is the input to fix first.
- **Partner yields are assumptions, and base results lean on them.** V9 shows the case without partner uplift.
- Customers are fractional and average-based. There is no seasonality, and no AUSTRAC deadline spike around the first annual compliance report (period to 30 Jun 2027). A spike would help C1 in mid 2027.
- **Demand-mode upside runs are ceilings, not forecasts.** They need two to three times the founder hours, and ignore competitive response and AI-built clones [O 01 S72].
- **Earned revenue is used throughout.** If Harbour counts invoiced revenue instead, annual prepay structures look about one to two months better.
- Prices come from search extracts (01 and 03 caveats) and must be checked on live pages.
- The script's whole-number rounding means CSV totals can differ from these tables by a few dollars.

## 8. Questions for Harbour (tagged with the decision they affect)

1. **Does the reinvest-half rule apply to cash after Stripe fees, and are delivery costs paid from the reinvested half?** I assumed yes to both. If delivery costs came off the top first, C2's downside would no longer be structurally negative. *Affects: C2's viability; A3.*
2. **Do the weekly founders' meeting and documentary approvals sit inside the 5 hours?** I assumed yes (4.17 h a month, 100 h in total). If not, every case gains about 100 hours. *Affects: Q3; hours-capped results.*
3. **How many founder hours does a Claude Code build really take?** I used Marlow's 150 hours for C1, cut to 60% in the automation-mature variants. *Affects: whether C4 can be added to C1.*
4. **Approve measuring search volume (Keyword Planner) as part of the paid test, under Q7 account creation.** *Affects: lead capacity, the single biggest unknown.*
5. **Is annual prepay with 2 months free acceptable as the default checkout?** It needs a 7-day renewal reminder and one-click cancel (03 section 4.2). *Affects: Q5 pricing.*

## 9. Confidence

| Area | Confidence | Reason |
|---|---|---|
| Arithmetic and mechanics | High | Scripted, reproducible, cap and reinvest rules enforced |
| Prices, fees, stack costs | Medium | Observed in the research files, from secondary extracts |
| CAC, close rates, churn | Low to medium | Calibrated to A9 and 01 assumptions, not measured |
| Lead capacity and partner yields | Low | No observed data |
| Founder minutes per customer | Low to medium | 03 workflow estimates; untested |
