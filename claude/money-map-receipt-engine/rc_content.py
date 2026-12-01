"""Scripts and timed visual beats for Money Map 'The Real Receipt' Ep 1: Car Insurance."""

# Each entry: (scene_id, mood, gap_after_s, spoken_for_tts, caption_display)

LONG_LINES = [
    # --- 0:00-0:16 COLD OPEN: BILL SHOCK ---
    ("cold_receipt", "surprised", 0.30,
     "Zero accidents. Zero tickets. The exact same car sitting in your driveway. Yet your car insurance renewal just jumped five hundred seventy-six dollars.",
     "Zero accidents. Same car. Yet your bill jumped $576."),
    ("cold_twist", "curious", 0.34,
     "Here's the wild part. While drivers got hammered with a thirty-two percent jump since twenty twenty-three, personal auto insurers just posted their best profit year in over a decade.",
     "Drivers paid +32% more. Insurers posted a 10-year profit record."),
    ("cold_promise", "serious", 0.42,
     "Forty-five point seven billion dollars in personal lines underwriting profit in twenty twenty-five. So let's put the average two thousand three hundred fifty-seven dollar US policy on the counter, and audit every single dollar.",
     "Let's audit every dollar on a $2,357 US car insurance receipt."),

    # --- ACT 1: THE 61-CENT CLAIMS BUCKET ---
    ("dollar_split", "curious", 0.34,
     "First, tear the receipt into one single dollar. According to twenty twenty-five industry filings tracked by the Wall Street Journal and NAIC, about sixty-one cents of every dollar you pay actually goes out to pay claims.",
     "61 cents of every $1 goes to paying actual claims."),
    ("dollar_split_rest", "calm", 0.38,
     "Another thirty-one cents pays for running the company... adjusters, agent commissions, TV ads, and lawyers. And the last eight cents? That's pure underwriting profit kept right off the top.",
     "31c goes to overhead & ads. 8c is pure underwriting profit."),
    ("dollar_to_bill", "serious", 0.44,
     "On a two thousand three hundred fifty-seven dollar annual bill, that means roughly one thousand four hundred thirty-eight dollars pays for crashes, seven hundred thirty-one dollars runs the insurer, and about one hundred eighty-eight dollars is straight profit before they invest a dime.",
     "$1,438 claims | $731 overhead | $188 profit before investing."),

    # --- ACT 2: THE $50,318 SENSOR CAR ---
    ("sensor_car", "surprised", 0.32,
     "Okay, so why did that sixty-one-cent claims bucket explode by more than fifty percent since twenty twenty? Start with what's bolted inside your bumper.",
     "Why did claims jump 50%+ since 2020? Look inside your bumper."),
    ("sensor_price", "serious", 0.36,
     "Kelley Blue Book puts the average new car price right around fifty thousand three hundred eighteen dollars. And modern bumpers and windshields aren't just plastic and glass anymore.",
     "Average new car: $50,318 (Kelley Blue Book) packed with sensors."),
    ("sensor_repair", "amused", 0.42,
     "They're packed with radar, parking cameras, and lane-assist sensors. [chuckle] A tiny fender bender that used to be a four-hundred-dollar plastic swap now requires sensor replacement and shop recalibration... easily turning into a two-thousand-dollar repair.",
     "A $400 bumper tap is now a $2,000+ sensor recalibration."),

    # --- ACT 3: INJURY & LAWSUIT INFLATION ---
    ("injury_bar", "serious", 0.34,
     "Line two on the receipt isn't metal at all. It's hospital bills and lawsuits. According to the Insurance Research Council, the average auto injury claim jumped from seventeen thousand dollars in twenty fifteen to twenty-eight thousand forty-five dollars.",
     "Average injury claim jumped from $17,014 to $28,045."),
    ("tort_bill", "curious", 0.38,
     "And in high-litigation states like New York, that average injury claim hits forty-six thousand seven hundred dollars. Across the US, auto liability lawsuit costs reached one hundred eighty-eight billion dollars, growing nearly four times faster than regular inflation.",
     "US auto liability lawsuit costs hit $188B (4x faster than inflation)."),
    ("injury_takeaway", "calm", 0.44,
     "Even if you never touch another bumper, your policy has to price in what happens if you ever get pulled into a courtroom.",
     "Every clean policy prices in higher medical & legal payouts."),

    # --- ACT 4: UNINSURED DRIVERS & THE CREDIT PENALTY ---
    ("uninsured_grid", "serious", 0.34,
     "Now look at line three. Roughly fifteen point four percent of US drivers on the road have zero insurance at all. That's nearly one in six cars passing you on the highway.",
     "15.4% of US drivers are uninsured (nearly 1 in 6 cars)."),
    ("uninsured_who", "calm", 0.36,
     "When an uninsured driver causes a wreck, someone still has to pay for the totaled car and the ER visit. That risk gets baked straight back into the bills of everyone who does pay.",
     "Insured drivers absorb the cost of uninsured wrecks."),
    ("credit_shock", "surprised", 0.32,
     "Wait for line four, because most drivers have no idea it's even on their receipt. [sigh] Your credit score.",
     "Line 4: Your credit score can cost more than a crash."),
    ("credit_math", "serious", 0.44,
     "NerdWallet's November twenty twenty-six study tracked identical clean drivers with zero accidents. With good credit, the average bill was two thousand three hundred fifty-seven dollars. With poor credit? Three thousand nine hundred forty-four dollars.",
     "Clean record + good credit: $2,357. Poor credit: $3,944."),
    ("credit_gap", "curious", 0.46,
     "That's a one thousand five hundred eighty-seven dollar penalty every single year... for a driver who never crashed once. In most US states, poor credit raises your bill more than causing an accident.",
     "+$1,587/year penalty for poor credit with a clean record."),

    # --- ACT 5: THE $148B FLOAT ENGINE ---
    ("profit_turn", "curious", 0.34,
     "Now here's the part insurers don't put in bold on your renewal notice. Back in twenty twenty-two and twenty twenty-three, auto insurers genuinely lost money because repair inflation hit faster than state regulators let them raise prices.",
     "In 2022-23 insurers lost money. Then came the rate catch-up."),
    ("combined_ratio", "serious", 0.36,
     "So they pushed through back-to-back double-digit hikes. By twenty twenty-five, personal auto's combined ratio dropped to ninety-one point eight percent... meaning ninety-one dollars and eighty cents went out for every hundred dollars collected.",
     "2025 personal auto combined ratio: 91.8% ($8.20 kept per $100)."),
    ("float_vault", "amused", 0.38,
     "But underwriting profit is only half the business model. You pay your premium upfront. Claims get paid months or years later. In between, insurers hold a giant pile of cash called the float, and invest it in bonds and stocks.",
     "Insurers invest your upfront cash ('the float') before paying claims."),
    ("float_total", "serious", 0.46,
     "Add investment income to underwriting gains, and US property and casualty insurers pulled in one hundred forty-eight billion dollars in net income after taxes in twenty twenty-five.",
     "Total US P&C net income in 2025: $148 billion after taxes."),

    # --- ACT 6: THE 2026 TWIST & BOTTOM LINE ---
    ("renewal_trap", "curious", 0.34,
     "So if insurers are making record profits and national rates finally started cooling in twenty twenty-six, why didn't your bill magically drop?",
     "If profits hit records in 2025, why didn't your bill drop?"),
    ("carrier_spread", "serious", 0.38,
     "Because renewal pricing counts on inertia. A November twenty twenty-six analysis found that for the exact same driver, same car, and same coverage, quotes across major insurers can differ by more than two thousand dollars a year.",
     "Same driver, same car: quotes differ by $2,000+/year."),
    ("final_receipt", "calm", 0.40,
     "Your two thousand three hundred fifty-seven dollar bill isn't a mystery. It's sensor-packed cars, courtroom inflation, uninsured drivers, credit scoring, and a float machine that rarely discounts loyal renewals.",
     "Sensors + lawsuits + credit scoring + renewal inertia = $2,357."),
    ("outro_tease", "warm", 0.50,
     "Next receipt on the counter: why a one hundred twenty dollar hotel room turns into one hundred eighty-nine dollars at checkout. Subscribe so you catch it, and drop what you're paying this year in the comments. Follow the money.",
     "Next receipt: $120 hotel -> $189 at checkout. Subscribe!"),
]

SHORT_LINES = [
    ("s_hook", "surprised", 0.26,
     "Zero accidents. Same car. So why did your car insurance jump five hundred seventy-six dollars?",
     "Zero accidents. Same car. Why did your bill jump $576?"),
    ("s_split", "curious", 0.28,
     "Audit a two thousand three hundred fifty-seven dollar US policy. Sixty-one cents of every dollar pays claims... thirty-one cents pays overhead... and eight cents is straight profit.",
     "$2,357 bill: 61c claims | 31c overhead | 8c profit."),
    ("s_sensors", "serious", 0.28,
     "First, average new cars hit fifty thousand dollars, packed with bumper radar and windshield cameras. A tiny dent now costs two grand to recalibrate.",
     "$50K cars + bumper sensors turn tiny dents into $2K jobs."),
    ("s_credit", "surprised", 0.30,
     "Second, the hidden line: clean drivers with poor credit pay three thousand nine hundred forty-four dollars... one thousand five hundred eighty-seven dollars more than good credit, with zero crashes.",
     "Hidden penalty: poor credit adds +$1,587/yr with 0 crashes."),
    ("s_profit", "serious", 0.30,
     "Meanwhile, US insurers just posted forty-five point seven billion in personal profit, plus investment float pushing net income to one hundred forty-eight billion.",
     "Insurers posted $45.7B profit + $148B total net income."),
    ("s_close", "warm", 0.40,
     "Same driver, different insurer, quotes differ by over two thousand dollars. Full bill audit linked below. Follow for the one hundred twenty dollar hotel bill next.",
     "Full $2,357 audit below. Next: the $189 '120' hotel bill."),
]

# Spoken-hook Facebook Reel: 3.5s punchy Chatterbox voice hook at the start, then fast visual + upbeat music beat!
REEL_HOOK_LINE = (
    "You pay two thousand three hundred fifty-seven dollars for car insurance. Here is where every single dollar goes.",
    "You pay $2,357 for car insurance. Where does it go?"
)

# Visual beats for the 33-second Facebook Reel (seconds 0.0 to 33.0)
# Beat 0 (0.0 - 4.2s): Spoken hook plays over slamming receipt
# Beats 1-6 (4.2 - 33.0s): Snappy visual X-ray audit synced to upbeat 104 BPM groove
REEL_BEATS = [
    (0.0, 4.5, "r_hook", "WHERE DOES YOUR $2,357 GO?", "ZERO ACCIDENTS. +32% SINCE 2023."),
    (4.5, 9.5, "r_claims", "61c -> PAYING CLAIMS", "$1,438 of your bill covers crashes & injuries"),
    (9.5, 14.5, "r_sensors", "$50,318 SENSOR CARS", "Bumper radar & cameras turn small dents into $2K+"),
    (14.5, 19.5, "r_overhead", "31c OVERHEAD | 8c PROFIT", "$45.7B record personal profit in 2025"),
    (19.5, 24.5, "r_credit", "THE HIDDEN CREDIT PENALTY", "Clean record + poor credit = +$1,587 EVERY YEAR"),
    (24.5, 29.0, "r_spread", "SAME DRIVER. $2,000+ GAP.", "Quotes for identical cars vary by over $2,000/yr"),
    (29.0, 33.0, "r_outro", "NEXT: $120 HOTEL -> $189", "FOLLOW MONEY MAP FOR MORE BILL AUDITS"),
]
