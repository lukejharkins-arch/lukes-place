"""LL Collective unit economics model (Ellery, 9 Dec 2026).

Month-by-month, Dec 2026 to Nov 2028 (24 months), for C1, C2, C4 and C1+C4.
All AUD ex GST. Labels in comments: [O Sx] observed (research file/source), [A] assumption.
Run: python3 unit_model.py  -> writes CSVs into ll-collective/research/
"""
import csv, copy, math, os

OUT = "/home/user/lukes-place/ll-collective/research"
MONTHS = []
y, m = 2026, 12
for _ in range(24):
    MONTHS.append(f"{y}-{m:02d}")
    m += 1
    if m == 13:
        y, m = y + 1, 1
N = len(MONTHS)
IDX = {k: i for i, k in enumerate(MONTHS)}
CAP_MONTHS = 3          # Dec, Jan, Feb are inside the $500 cap window (to 15 Feb 2027) [charter; conservative: all of Feb]
CAP = 500.0
TARGET = 500_000.0
HOURS_BUDGET_MONTH = 5 * 52 / 12   # 21.67 h [charter]
HOURS_BUDGET = 520.0

# ---------- shared cost and fee assumptions ----------
STRIPE_PCT = 0.0165       # [O 03 S8-S11] AU domestic cards from 1 Oct 2026
STRIPE_FIXED = 0.30
STRIPE_BILLING = 0.007    # [O 03 S12-S14] Stripe Billing on subscription volume
GST = 1.10                # customers pay GST-inclusive; fee is charged on the gross [A5: registered before sales]
VERCEL_PRO = 31.0         # [O 03 S4] from first revenue (Hobby is non-commercial)
SUPABASE_PRO = 38.75      # [O 03 S6] from first paying customer
RESEND = 31.0             # [O 03 S19] from 20 active customers
DOMAIN_UPFRONT = 25.0     # [A, 01 section 7 test budget]
COLD_TOOL = 60.0          # [O 03 S22] Smartlead base
COLD_PER_MAILBOX = 13.2   # [O 03 S24] Workspace flexible 11.80 + 1.40 secondary domain amortised
CONTACTS_PER_MAILBOX = 525  # [A 02] 25 a day x 21 sending days
PI_INSURANCE = 150.0      # [A] professional indemnity, about $1,800 a year, from 10 active customers (01 Q2)
LEGAL_CHECK = 550.0       # [A 02: $300 to $800] Spam Act / terms review, first month of reinvest pool
FIXED_HOURS = 2.17 + 1.0 + 1.0  # weekly 30-min founders' meeting [charter s6], documentary approvals 1 h, admin/BAS 1 h [A]
MAINT_HOURS = 2.0         # product upkeep and regulatory updates after build [A]
ADS_MGMT_HOURS = 1.0      # per month while paid search runs [A]
COLD_SETUP_HOURS = 4.0    # one-off per line [A]
PARTNER_SIGN_HOURS = 1.5  # [O 02: 60 to 120 min per partner signed]
PARTNER_UPKEEP_HOURS = 0.25

S = ("down", "base", "up")


def sc(d, b, u):
    return {"down": d, "base": b, "up": u}


# ---------- product lines ----------
LINES = {
    "C1": dict(
        label="C1 AML/CTF Tranche 2 SaaS",
        first_sale=sc(IDX["2027-04"], IDX["2027-02"], IDX["2027-01"]),  # [A7 says Mar 2027; base one month earlier if Dec/Jan test runs]
        setup=sc(0, 199, 299),            # [01: base $199; conservative no setup]
        monthly=sc(99, 161, 211),         # [01: $149 + $12 ID-check margin; conservative $99; benchmarks $59 to $299 O S3-S6]
        churn=sc(0.025, 0.015, 0.010),    # [01: 1.5% base, 2.5% conservative]
        cogs=sc(4.0, 3.4, 3.0),           # [03 1.8a: Claude ~A$68 per 20 customers]
        onboard_cogs=0.0,
        gap_price=0.0, gap_per_sub=sc(0, 0, 0),
        cold_pool=[(0, 20000), (IDX["2027-07"], 15000)],  # [A] published RE/BA addresses, then accountants and conveyancers; 80k entities [O 01 S1]
        cold_lead=sc(0.0034, 0.005, 0.0087),  # [O 02 S15 meeting rates 0.34%/0.87%; 0.5% async trial start A]
        cold_close=sc(0.15, 0.20, 0.25),      # [A 02: 20% close]
        paid_cpl=sc(140, 103, 80),            # [O 02 S53: US$66.69 x 1.54 = A$103; S54 business services higher]
        paid_close=sc(0.22, 0.30, 0.35),      # [A] calibrated so CAC ~ $350 base, ~$640 down (A9)
        paid_cap=[(0, sc(20, 40, 60)), (IDX["2027-07"], sc(40, 80, 100))],  # [A] leads a month search volume can supply
        partner_start=sc(IDX["2027-10"], IDX["2027-07"], IDX["2027-06"]),  # [O 02: start after 3+ customers; 2 to 6 months]
        partner_rate=sc(0.33, 0.5, 1.0), partner_max=sc(4, 8, 12),
        partner_yield=sc(0.4, 1.0, 1.5),      # [A] customers a month per active partner (franchise group, consultant, accountant)
        commission=0.20,                      # [O 02 S77: median 20% recurring]
        referral=sc(0.0025, 0.005, 0.01),     # [A; O 02 S78 referral 10-40% of new SaaS customers]
        organic_start=sc(IDX["2027-12"], IDX["2027-09"], IDX["2027-07"]),  # [O 02 S45,S46: SEO 6-12 months]
        organic_end=sc(1, 3, 6),
        lag=sc(1.0, 0.5, 0.25),               # sales cycle in months [A: self-serve, deadline-driven]
        onboard_min=sc(20, 10, 7),            # [O 03: ~7 min once at onboarding]
        ops_min_first=9.0,                    # [O 03: ~9 min per customer per month]
        ops_min=sc(9, 5, 3),                  # [03 levers: fall to ~3 min]
        build_hours=150, build_pre=40, build_months=4,      # [01: build 150 h; A: 40 h MVP before first sale, rest paced over 8 months]
    ),
    "C2": dict(
        label="C2 AI voice receptionist, allied health",
        first_sale=sc(IDX["2027-05"], IDX["2027-03"], IDX["2027-02"]),
        setup=sc(0, 299, 499),            # [A; O 01 S22 LANA ~$1,000 setup in trades]
        monthly=sc(199, 249, 299),        # [01: $249 base, $199 conservative; O S19,S27 $99 to $329]
        churn=sc(0.05, 0.03, 0.02),       # [01: 3% base, 5% conservative]
        cogs=sc(109, 76, 65),             # [03 1.6: A$0.20/min x 300-450 min + A$4.65 number; 01 S28,S29]
        onboard_cogs=0.0,
        gap_price=0.0, gap_per_sub=sc(0, 0, 0),
        cold_pool=[(0, 15000)],           # [A] AU allied health clinics with published role addresses
        cold_lead=sc(0.0034, 0.005, 0.0087),
        cold_close=sc(0.15, 0.20, 0.30),  # trial to paid [A]
        paid_cpl=sc(140, 103, 80),
        paid_close=sc(0.20, 0.25, 0.32),  # CAC ~ $700 down (01 conservative), $412 base, $250 up
        paid_cap=[(0, sc(20, 40, 60))],
        partner_start=sc(IDX["2027-11"], IDX["2027-08"], IDX["2027-06"]),
        partner_rate=sc(0.25, 0.33, 0.75), partner_max=sc(3, 6, 10),
        partner_yield=sc(0.3, 0.75, 1.5),
        commission=0.20,
        referral=sc(0.0025, 0.005, 0.01),
        organic_start=sc(IDX["2027-09"], IDX["2027-05"], IDX["2027-04"]),  # Cliniko/Halaxy directory listing [O 01 S25; terms unknown Q7]
        organic_end=sc(1.5, 3, 6),
        lag=sc(1.5, 1.0, 0.5),            # 14-day trial plus set-up [01]
        onboard_min=sc(45, 30, 15),       # [01: 0.5 h a customer]
        ops_min_first=15.0,
        ops_min=sc(15, 9, 5),             # [01: 0.15 h a customer a month live-call failures]
        build_hours=140, build_pre=50, build_months=4,  # [A] voice agent plus Cliniko integration
    ),
    "C4": dict(
        label="C4 NDIS and aged care audit-ready subscription",
        first_sale=sc(IDX["2027-03"], IDX["2027-01"], IDX["2027-01"]),  # [01: fastest; $99 gap check]
        setup=sc(297, 497, 697),          # [01: $497 base, $297 conservative]
        monthly=sc(39, 59, 79),           # [01: $59 base, $39 conservative]
        churn=sc(0.03, 0.02, 0.015),      # [A]
        cogs=sc(2.5, 2.0, 2.0),           # [A, 03 Claude unit costs]
        onboard_cogs=10.0,                # [A] heavier one-off document generation
        gap_price=99.0, gap_per_sub=sc(0.5, 1.0, 1.5),  # [01: $99 gap check wedge] gap-check-only buyers per subscriber [A]
        cold_pool=[(0, 15000)],           # [A] of 26,282 registered NDIS providers [O 01 S30] plus aged care
        cold_lead=sc(0.0034, 0.005, 0.0087),
        cold_close=sc(0.15, 0.20, 0.25),
        paid_cpl=sc(105, 75, 60),         # [O 02 S57 AU CPL $15 to $65 on Meta; Google higher]
        paid_close=sc(0.30, 0.30, 0.33),  # CAC ~ $350 down, $250 base (01), $182 up
        paid_cap=[(0, sc(20, 40, 60)), (IDX["2027-07"], sc(30, 60, 80))],  # aged care standards demand [A]
        partner_start=sc(IDX["2027-10"], IDX["2027-07"], IDX["2027-06"]),
        partner_rate=sc(0.33, 0.5, 1.0), partner_max=sc(4, 8, 12),
        partner_yield=sc(0.3, 0.75, 1.5),
        commission=0.20,
        referral=sc(0.0025, 0.005, 0.01),
        organic_start=sc(IDX["2027-12"], IDX["2027-09"], IDX["2027-07"]),
        organic_end=sc(1, 3, 5),
        lag=sc(1.0, 0.5, 0.25),
        onboard_min=sc(45, 30, 15),       # [01: ~0.5 h auditor-feedback exceptions]
        ops_min_first=9.0,
        ops_min=sc(8, 4, 2),
        build_hours=110, build_pre=30, build_months=3,  # [A]
    ),
}

CASES = {
    "c1": dict(lines=["C1"], build_override=None),
    "c2": dict(lines=["C2"], build_override=None),
    "c4": dict(lines=["C4"], build_override=None),
    "c1c4": dict(lines=["C1", "C4"], build_override={"C1": (150, 40), "C4": (60, 15)}),  # [01: C4 shares ~60% of C1 build]
}


def resolve(line, scen, variant):
    """Flatten a line's scenario values and apply a pricing variant."""
    L = {}
    for k, v in line.items():
        if isinstance(v, dict) and set(v.keys()) == set(S):
            L[k] = v[scen]
        else:
            L[k] = copy.deepcopy(v)
    L["paid_cap"] = [(i, c[scen]) for i, c in line["paid_cap"]]
    L.setdefault("cold_review_min", 7.5)
    L.setdefault("paid_review_min", 2.0)
    L["annual_share"] = 0.0
    L["close_mult"] = 1.0
    v = variant or {}
    name = L["label"][:2]
    if v.get("annual"):
        L["annual_share"] = v["annual"]
    if v.get("tier"):
        t = v["tier"].get(name)
        if t:
            L["monthly"] *= t[0]
            L["close_mult"] *= t[1]
    if v.get("setup"):
        s = v["setup"].get(name)
        if s:
            L["setup"] = s[0]
            L["close_mult"] *= s[1]
    if v.get("partner"):
        p = v["partner"]
        L["partner_rate"] *= p[0]; L["partner_max"] *= p[0]; L["partner_yield"] *= p[1]
        L["partner_start"] = max(0, L["partner_start"] - p[2])
    for k, mult in (v.get("mult") or {}).items():
        if k == "paid_cap":
            L["paid_cap"] = [(i, c * mult) for i, c in L["paid_cap"]]
        else:
            L[k] *= mult
    for k, val in (v.get("set") or {}).items():
        L[k] = val
    return L


def cap_at(sched, t):
    c = 0
    for i, v in sched:
        if t >= i:
            c = v
    return c


def stripe_fee(amount_ex, n_payments, subscription):
    if n_payments <= 0 or amount_ex <= 0:
        return 0.0
    gross = amount_ex * GST
    f = gross * STRIPE_PCT + STRIPE_FIXED * n_payments
    if subscription:
        f += gross * STRIPE_BILLING
    return f


def run(case, scen, variant=None, hours_cap=False):
    lines = {k: resolve(LINES[k], scen, variant) for k in CASES[case]["lines"]}
    bo = CASES[case]["build_override"]
    st = {}
    s_backlog = {}
    for k, L in lines.items():
        st[k] = dict(m_active=0.0, ann={}, part_active=0.0, partners=0.0, pending=[0.0] * (N + 3),
                     pool_left=0, pool_added=set(), cust_total=0.0, cold_started=False)
        if bo:
            L["build_hours"], L["build_pre"] = bo[k]
        sched = [0.0] * N
        fs = max(1, L["first_sale"])
        for i in range(fs):
            sched[i] += L["build_pre"] / fs
        L["build_hours"] *= L.get("build_mult", 1.0); L["build_pre"] *= L.get("build_mult", 1.0)
        for i in range(fs):
            sched[i] = L["build_pre"] / fs
        post = L["build_hours"] - L["build_pre"]
        s_backlog[k] = post if hours_cap else 0.0
        for i in range(fs, min(N, fs + 8)):
            sched[i] += 0.0 if hours_cap else post / 8
        for i in range(min(N, fs + 8), N):
            sched[i] += MAINT_HOURS / len(lines)
        L["build_sched"] = sched
    pool = 0.0
    cap_spent = 0.0
    backlog_left = sum(s_backlog.values())
    cum_rev = cum_hours = cum_cash = 0.0
    rows = []
    legal_done = False
    any_sale_idx = min(L["first_sale"] for L in lines.values())
    for t in range(N):
        r = dict(case=case, scenario=scen, month=MONTHS[t])
        leads_cold = leads_paid = leads_other = 0.0
        new_c = churned = 0.0
        rev = cash = fees = cogs = comm = ads = cold_cost = 0.0
        hours = FIXED_HOURS
        in_cap = t < CAP_MONTHS
        # ---------- non-discretionary fixed costs ----------
        fixed = 0.0
        if t == 0:
            fixed += DOMAIN_UPFRONT
        if t >= any_sale_idx:
            fixed += VERCEL_PRO + (SUPABASE_PRO if not in_cap else 0.0)  # Supabase Free during the 90-day test [03 1.8a lean]
        active_prev = sum(s["m_active"] + sum(s["ann"].values()) for s in st.values())
        if active_prev >= 20:
            fixed += RESEND
        if active_prev >= 10:
            fixed += PI_INSURANCE
        if not in_cap and not legal_done and t >= any_sale_idx and pool >= LEGAL_CHECK + 300:
            fixed += LEGAL_CHECK; legal_done = True   # deferred until the reinvest pool can pay for it
        # cold email infrastructure per line (warm-up starts one month before first sale)
        cold_lines = []
        for k, L in lines.items():
            s = st[k]
            for i, n in L["cold_pool"]:
                if t >= i and i not in s["pool_added"]:
                    s["pool_left"] += n; s["pool_added"].add(i)
            if t >= L["first_sale"] - 1 and s["pool_left"] > 0:
                cold_lines.append(k)
        mailboxes_each = 2 if in_cap or pool < 1500 else 4
        if cold_lines:
            cold_cost = COLD_TOOL + COLD_PER_MAILBOX * mailboxes_each * len(cold_lines)
        nondisc = fixed + cold_cost
        # ---------- paid budget available (reinvest-half rule) ----------
        if in_cap:
            if cap_spent + nondisc > CAP:   # drop to one mailbox per line, then no cold email
                mailboxes_each = 1
                cold_cost = (COLD_TOOL + COLD_PER_MAILBOX * len(cold_lines)) if cold_lines else 0.0
                if cap_spent + fixed + cold_cost > CAP:
                    cold_cost = 0.0; cold_lines = []
                nondisc = fixed + cold_cost
            avail = max(0.0, CAP - cap_spent - nondisc)
            avail = min(avail, 150.0 if t >= 1 else 0.0)  # ads only after the offer exists [01 test: $150 ads]
        else:
            avail = max(0.0, pool - nondisc)
        # founder-hours cap: how many new customers can this month's (banked) hours absorb?
        allow_left = 1e12
        if hours_cap:
            bank = HOURS_BUDGET_MONTH * (t + 1) - cum_hours
            committed = FIXED_HOURS
            per_new = []
            for k, L in lines.items():
                s_ = st[k]
                committed += L["build_sched"][t]
                a_ = s_["m_active"] + sum(s_["ann"].values())
                committed += (min(a_, 20) * L["ops_min_first"] + max(0.0, a_ - 20) * L["ops_min"]) / 60 + s_["partners"] * PARTNER_UPKEEP_HOURS
                if t >= L["first_sale"]:
                    per_new.append((L["onboard_min"] + L["ops_min"] + L["paid_review_min"] / L["paid_close"]) / 60)
            if per_new:
                allow_left = max(2.0, max(0.0, bank - committed) / (sum(per_new) / len(per_new)))  # founders always take at least 2 new customers a month [A]
            if not in_cap:
                min_cac = min([L["paid_cpl"] / L["paid_close"] for L in lines.values()])
                avail = min(avail, allow_left * min_cac)
        # desired paid spend per line, allocated by first-year value / CAC
        order = []
        for k, L in lines.items():
            if t < L["first_sale"]:
                continue
            cap_leads = cap_at(L["paid_cap"], t)
            cac = L["paid_cpl"] / (L["paid_close"] * L["close_mult"])
            yr1 = L["setup"] + L["gap_price"] * L["gap_per_sub"] + 12 * L["monthly"] * (1 - L["churn"]) ** 6
            order.append((yr1 / cac, k, cap_leads * L["paid_cpl"]))
        order.sort(reverse=True)
        paid_spend = {}
        for _, k, want in order:
            sp = min(want, avail); paid_spend[k] = sp; avail -= sp
        ads = sum(paid_spend.values())
        # ---------- per line funnel ----------
        line_new = {}
        for k, L in lines.items():
            s = st[k]
            if t == 0:
                pass
            # build hours
            hours += L["build_sched"][t]
            if t < L["first_sale"]:
                if t == L["first_sale"] - 1 and s["pool_left"] > 0:
                    hours += COLD_SETUP_HOURS
                continue
            cm = L["close_mult"]
            # cold email (sends start at first sale)
            sent = 0.0
            if k in cold_lines:
                sent = min(s["pool_left"], mailboxes_each * CONTACTS_PER_MAILBOX)
                s["pool_left"] -= sent
            lc = sent * L["cold_lead"]
            leads_cold += lc
            conv = lc * L["cold_close"] * cm
            # paid search
            lp = paid_spend.get(k, 0.0) / L["paid_cpl"]
            leads_paid += lp
            conv += lp * L["paid_close"] * cm
            if lp > 0:
                hours += ADS_MGMT_HOURS
            hours += lc * L["cold_review_min"] / 60 + lp * L["paid_review_min"] / 60  # [O 02: 5 to 10 min per positive reply; paid leads self-serve, AI triage A]
            # partners (customers arrive two months after a partner signs)
            part_new = 0.0
            if t >= L["partner_start"] and s["partners"] < L["partner_max"]:
                add = min(L["partner_rate"], L["partner_max"] - s["partners"])
                s["partners"] += add
                s.setdefault("psign", {})[t] = add
                hours += add * PARTNER_SIGN_HOURS
            productive = sum(v for i, v in s.get("psign", {}).items() if t - i >= 2)
            part_new = productive * L["partner_yield"] * cm
            hours += s["partners"] * PARTNER_UPKEEP_HOURS
            # referral and organic
            act = s["m_active"] + sum(s["ann"].values())
            ref = act * L["referral"]
            org = 0.0
            if t >= L["organic_start"]:
                span = max(1, (N - 1) - L["organic_start"])
                org = L["organic_end"] * (t - L["organic_start"] + 1) / (span + 1)
            leads_other += (part_new + ref + org) / 0.5  # reported leads: assume 50% of warm referrals convert [A]
            # sales cycle lag on outbound and paid conversions
            lag = L["lag"]; fl = int(math.floor(lag)); fr = lag - fl
            s["pending"][t + fl] += conv * (1 - fr)
            s["pending"][t + fl + 1] += conv * fr
            new = s["pending"][t] + part_new + ref + org
            s["pending"][t] = 0.0
            if new > allow_left:   # hours-capped: excess demand is turned away (waitlisted, not served)
                f_ = allow_left / new
                new *= f_; part_new *= f_
            allow_left -= new
            # churn on existing base (monthly plans), annual renewals
            ch = s["m_active"] * L["churn"]
            s["m_active"] -= ch
            s["part_active"] *= (1 - L["churn"])
            ann_ret = min(0.97, (1 - L["churn"]) ** 12 + 0.05)   # [A] annual buyers slightly stickier
            ren_cash = 0.0
            for i in list(s["ann"].keys()):
                if (t - i) > 0 and (t - i) % 12 == 0:
                    lost = s["ann"][i] * (1 - ann_ret)
                    s["ann"][i] -= lost; ch += lost
                    ren_cash += s["ann"][i] * L["monthly"] * 10
            churned += ch
            new_ann = new * L["annual_share"]
            new_m = new - new_ann
            s["m_active"] += new_m
            s["ann"][t] = s["ann"].get(t, 0.0) + new_ann
            s["part_active"] += part_new
            s["cust_total"] += new
            new_c += new
            line_new[k] = new
            ann_active = sum(s["ann"].values())
            # revenue earned (annual recognised monthly) and cash
            sub_rev = s["m_active"] * L["monthly"] + ann_active * L["monthly"] * 10 / 12
            setup_rev = new * L["setup"]
            gap_rev = new * L["gap_per_sub"] * L["gap_price"]
            rev += sub_rev + setup_rev + gap_rev
            ann_cash = new_ann * L["monthly"] * 10 + ren_cash
            m_cash = s["m_active"] * L["monthly"]
            cash += m_cash + ann_cash + setup_rev + gap_rev
            fees += stripe_fee(m_cash, s["m_active"], True) + stripe_fee(ann_cash, new_ann, True)
            fees += stripe_fee(setup_rev + gap_rev, new * (1 + L["gap_per_sub"]), False)
            cogs += (s["m_active"] + ann_active) * L["cogs"] + new * L["onboard_cogs"]
            share_part = s["part_active"] / max(1e-9, s["m_active"] + ann_active)
            comm += L["commission"] * min(1.0, share_part) * (sub_rev)
            # founder hours: onboarding plus operations
            first_n = min(new, max(0.0, 10 - (s["cust_total"] - new)))
            hours += new * L["onboard_min"] / 60 + first_n * 20 / 60
            a = s["m_active"] + ann_active
            hours += (min(a, 20) * L["ops_min_first"] + max(0.0, a - 20) * L["ops_min"]) / 60
        if hours_cap and backlog_left > 0 and t >= any_sale_idx:
            spare = HOURS_BUDGET_MONTH * (t + 1) - cum_hours - hours
            b_ = min(backlog_left, max(0.0, spare))
            hours += b_; backlog_left -= b_
        stack = fixed + cogs
        cac_spend = ads + cold_cost
        total_spend = stack + comm + cac_spend
        net_cash = cash - fees
        op_profit = rev - fees - stack - comm - cac_spend
        if in_cap:
            cap_spent += fixed + cold_cost + ads   # cash outlay against the $500 cap (COGS and fees paid from receipts)
            pool += 0.5 * net_cash - cogs - comm
        else:
            pool += 0.5 * net_cash - total_spend
        cum_rev += rev; cum_hours += hours; cum_cash += net_cash
        active = sum(s["m_active"] + sum(s["ann"].values()) for s in st.values())
        def fmt_price(key):
            return " / ".join(f"{k}:{lines[k][key]:.0f}" for k in lines)
        r.update(
            price_setup=fmt_price("setup"), price_monthly=fmt_price("monthly"),
            annual_share=lines[next(iter(lines))]["annual_share"],
            leads_cold_email=round(leads_cold, 1), leads_paid=round(leads_paid, 1), leads_partner_referral_organic=round(leads_other, 1),
            leads_total=round(leads_cold + leads_paid + leads_other, 1),
            new_customers=round(new_c, 2), churned=round(churned, 2), active_customers=round(active, 1),
            revenue_earned=round(rev, 0), cum_revenue_earned=round(cum_rev, 0),
            cash_collected=round(cash, 0), stripe_fees=round(fees, 0), net_cash=round(net_cash, 0),
            stack_and_delivery_costs=round(stack, 0), partner_commissions=round(comm, 0),
            cac_spend=round(cac_spend, 0), paid_ads=round(ads, 0), cold_email=round(cold_cost, 0),
            operating_profit=round(op_profit, 0), founder_take=round(0.5 * net_cash, 0),
            reinvest_pool_end=round(pool, 0), cap_window_spend_cum=round(cap_spent, 0),
            founder_hours=round(hours, 1), cum_founder_hours=round(cum_hours, 1),
            build_backlog_hours=round(backlog_left, 1), hours_budget_cum=round(HOURS_BUDGET_MONTH * (t + 1), 1),
        )
        rows.append(r)
    return rows


def summary(rows):
    cum = rows[-1]["cum_revenue_earned"]
    hit = next((r["month"] for r in rows if r["cum_revenue_earned"] >= TARGET), "not reached")
    yr = sum(r["revenue_earned"] for r in rows if r["month"] >= "2027-12")
    be = next((r["month"] for r in rows if r["operating_profit"] > 0 and r["month"] > "2027-01"), "never")
    return dict(
        case=rows[0]["case"], scenario=rows[0]["scenario"],
        cum_revenue_to_nov28=cum, revenue_dec27_nov28=round(yr, 0), month_500k_reached=hit,
        active_customers_nov28=rows[-1]["active_customers"],
        gross_new_customers=round(sum(r["new_customers"] for r in rows), 0),
        mrr_nov28=rows[-1]["revenue_earned"],
        cash_collected_net=round(sum(r["net_cash"] for r in rows), 0),
        stripe_fees=round(sum(r["stripe_fees"] for r in rows), 0),
        cac_spend=round(sum(r["cac_spend"] for r in rows), 0),
        operating_profit=round(sum(r["operating_profit"] for r in rows), 0),
        founder_take=round(sum(r["founder_take"] for r in rows), 0),
        first_profitable_month=be,
        leads_total=round(sum(r["leads_total"] for r in rows), 0),
        leads_nov28=rows[-1]["leads_total"],
        cap_window_spend=rows[CAP_MONTHS - 1]["cap_window_spend_cum"],
        founder_hours=rows[-1]["cum_founder_hours"],
        hours_vs_budget_pct=round(100 * rows[-1]["cum_founder_hours"] / HOURS_BUDGET, 0),
        peak_month_hours=max(r["founder_hours"] for r in rows),
        min_pool=min(r["reinvest_pool_end"] for r in rows),
    )


def write_csv(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)


# ---------- pricing variants (question 5) ----------
VARIANTS = {
    "V0 monthly (as modelled)": {},
    "V1 annual prepay 50% take-up, 2 months free": {"annual": 0.5},
    "V2 higher setup (C1 $499, C4 $797, C2 $799), close x0.85": {"setup": {"C1": (499, 0.85), "C4": (797, 0.85), "C2": (799, 0.85)}},
    "V3 three tiers (ARPA x1.22 C1, x1.25 C4, x1.15 C2), close x1.05": {"tier": {"C1": (1.22, 1.05), "C4": (1.25, 1.05), "C2": (1.15, 1.05)}},
    "V4 partner and reseller led (2x partners, 1.5x yield, start 2 months earlier)": {"partner": (2.0, 1.5, 2)},
    "V5 combined: tiers + annual prepay 50% + partners": {"tier": {"C1": (1.22, 1.05), "C4": (1.25, 1.05), "C2": (1.15, 1.05)}, "annual": 0.5, "partner": (2.0, 1.5, 2)},
}


def solve(case, scen, key, lo, hi, base_variant=None, increasing=True, metric="rev"):
    """Bisection: smallest (or largest) multiplier on `key` that reaches the target."""
    def f(x):
        v = copy.deepcopy(base_variant or {})
        for kk in (key if isinstance(key, tuple) else (key,)):
            v.setdefault("mult", {})[kk] = x
        rows = run(case, scen, v)
        if metric == "rev":
            return rows[-1]["cum_revenue_earned"] - TARGET
        return HOURS_BUDGET - rows[-1]["cum_founder_hours"]
    flo, fhi = f(lo), f(hi)
    if (flo >= 0) == (fhi >= 0):
        return "always" if flo >= 0 else None
    for _ in range(40):
        mid = (lo + hi) / 2
        if (f(mid) >= 0) == (fhi >= 0):
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


if __name__ == "__main__":
    all_sum = []
    for case in CASES:
        rows = []
        for mode in ("demand", "hours_capped"):
            for scen in S:
                rr = run(case, scen, hours_cap=(mode == "hours_capped"))
                for r in rr:
                    r["mode"] = mode
                rows += rr
                sm = summary(rr); sm["mode"] = mode
                all_sum.append(sm)
        write_csv(f"{OUT}/model-{case}.csv", rows)
    write_csv(f"{OUT}/model-summary.csv", all_sum)

    # unit economics per line (one customer)
    unit = []
    for k, line in LINES.items():
        for scen in S:
            L = resolve(line, scen, None)
            fee_pct = GST * (STRIPE_PCT + STRIPE_BILLING)
            m_net = L["monthly"] * (1 - fee_pct) - STRIPE_FIXED
            margin = m_net - L["cogs"]
            upfront = L["setup"] + L["gap_per_sub"] * L["gap_price"]
            up_net = upfront * (1 - GST * STRIPE_PCT) - L["onboard_cogs"]
            cac_paid = L["paid_cpl"] / L["paid_close"]
            cac_cold = (COLD_TOOL + 2 * COLD_PER_MAILBOX) / (2 * CONTACTS_PER_MAILBOX * L["cold_lead"] * L["cold_close"])
            life = 1 / L["churn"]
            ltv = up_net + margin * life
            pool_m = 0.5 * m_net - L["cogs"]
            pool_up = 0.5 * upfront * (1 - GST * STRIPE_PCT) - L["onboard_cogs"]
            pay_pool = max(0.0, (cac_paid - pool_up)) / pool_m if pool_m > 0 else float("inf")
            pay_gm = max(0.0, (cac_paid - up_net)) / margin
            # annual prepay: pool gets half of 10 months up front
            ann_up = 0.5 * 10 * L["monthly"] * (1 - fee_pct) + pool_up - 12 * L["cogs"]
            unit.append(dict(line=k, scenario=scen, setup=L["setup"], monthly=L["monthly"], gap_check_rev_per_sub=round(L["gap_per_sub"] * L["gap_price"], 0),
                             monthly_churn=L["churn"], net_monthly_after_stripe=round(m_net, 2), delivery_cost_month=L["cogs"],
                             gross_margin_pct=round(100 * margin / L["monthly"], 1), expected_life_months=round(life, 1),
                             ltv_gross_margin=round(ltv, 0), cac_paid_search=round(cac_paid, 0), cac_cold_email_cash=round(cac_cold, 0),
                             ltv_to_cac=round(ltv / cac_paid, 1), payback_months_gross_margin=round(pay_gm, 1),
                             payback_months_reinvest_half=round(pay_pool, 1),
                             reinvest_pool_from_annual_prepay_signup=round(ann_up, 0),
                             annual_prepay_signups_fund_new_customers=round(ann_up / cac_paid, 2)))
    write_csv(f"{OUT}/model-unit-economics.csv", unit)

    AUTOMATION = {"set": {"ops_min": 1.5, "ops_min_first": 4.0, "onboard_min": 3.0, "cold_review_min": 3.0, "paid_review_min": 0.5, "build_mult": 0.6}}
    VARIANTS["V6 V5 plus automation-mature operations (1.5 min/customer-month, 3 min onboarding, build hours x0.6)"] = dict(VARIANTS["V5 combined: tiers + annual prepay 50% + partners"], **AUTOMATION)
    VARIANTS["V7 monthly pricing plus automation-mature operations (as V6)"] = dict(AUTOMATION)
    VARIANTS["V8 annual prepay 50% plus automation-mature operations"] = dict({"annual": 0.5}, **AUTOMATION)
    VARIANTS["V9 tiers + annual prepay 50% plus automation-mature operations (no partner uplift)"] = dict({"tier": VARIANTS["V3 three tiers (ARPA x1.22 C1, x1.25 C4, x1.15 C2), close x1.05"]["tier"], "annual": 0.5}, **AUTOMATION)

    # pricing structures
    price_rows = []
    for case in CASES:
        for vname, v in VARIANTS.items():
            for mode in ("demand", "hours_capped"):
                for scen in ("down", "base", "up"):
                    rr = run(case, scen, v, hours_cap=(mode == "hours_capped"))
                    sm = summary(rr)
                    ads_h1 = sum(r["paid_ads"] for r in rr if r["month"] <= "2027-06")
                    ads_2027 = sum(r["paid_ads"] for r in rr if r["month"] <= "2027-11")
                    cust_0627 = next(r["active_customers"] for r in rr if r["month"] == "2027-06")
                    cust_1127 = next(r["active_customers"] for r in rr if r["month"] == "2027-11")
                    price_rows.append(dict(case=case, structure=vname, mode=mode, scenario=scen,
                                           cum_revenue_to_nov28=sm["cum_revenue_to_nov28"], month_500k_reached=sm["month_500k_reached"],
                                           revenue_dec27_nov28=sm["revenue_dec27_nov28"],
                                           active_jun27=cust_0627, active_nov27=cust_1127, active_nov28=sm["active_customers_nov28"],
                                           paid_ads_to_jun27=round(ads_h1, 0), paid_ads_to_nov27=round(ads_2027, 0),
                                           cash_collected_net=sm["cash_collected_net"], operating_profit=sm["operating_profit"],
                                           founder_hours=sm["founder_hours"]))
    write_csv(f"{OUT}/model-pricing.csv", price_rows)

    # thresholds: one input at a time, others at scenario values, demand mode (hours reported separately)
    th = []
    tests = [
        ("paid_cap", "paid lead capacity a month", 0.05, 20),
        ("paid_cpl", "cost per paid lead (CAC moves with it)", 0.05, 8),
        ("monthly", "monthly price", 0.2, 6),
        ("churn", "monthly churn", 0.0, 12),
        ("partner_yield", "customers per partner a month", 0.0, 40),
        ("cold_lead", "cold email lead rate per contact", 0.0, 30),
    ]
    def val(case, key, scen, x):
        out = []
        for k in CASES[case]["lines"]:
            L = resolve(LINES[k], scen, None)
            v = L["paid_cap"][-1][1] if key == "paid_cap" else L[key]
            out.append(f"{k}: {v:g} -> {v * x:.4g}")
        return "; ".join(out)
    for case in CASES:
        for key, label, lo, hi in tests:
            for scen in ("down", "base"):
                x = solve(case, scen, key, lo, hi)
                th.append(dict(case=case, scenario=scen, input=label,
                               multiplier_to_hit_500k=("already above target across the range" if x == "always" else round(x, 3) if x is not None else "not reachable in range"),
                               base_to_threshold=(val(case, key, scen, x) if isinstance(x, float) else "")))
        TIME = ("ops_min", "ops_min_first", "onboard_min", "cold_review_min", "paid_review_min")
        for scen in ("down", "base"):
            x = solve(case, scen, TIME, 0.0, 5, metric="hours")
            th.append(dict(case=case, scenario=scen, input="all customer-facing founder minutes (onboarding, ops, lead review) to fit 520 h at the modelled demand",
                           multiplier_to_hit_500k=("fits 520 h even at 5x base minutes (demand is too low to bind)" if x == "always" else round(x, 3) if x is not None else "not reachable: fixed and build hours plus demand exceed 520 even at zero minutes"),
                           base_to_threshold=(val(case, "ops_min", scen, x) + " (ops min); " + val(case, "onboard_min", scen, x) + " (onboarding min)" if isinstance(x, float) else "")))
    write_csv(f"{OUT}/model-thresholds.csv", th)

    for s_ in all_sum:
        print({k: s_[k] for k in ("case", "mode", "scenario", "cum_revenue_to_nov28", "revenue_dec27_nov28", "month_500k_reached", "active_customers_nov28", "gross_new_customers", "cac_spend", "operating_profit", "founder_hours", "cap_window_spend", "min_pool", "leads_total", "leads_nov28")})
