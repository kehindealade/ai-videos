"""Scripts & scene beats for Money Map 'The Real Receipt' Ep 2: Hotel & Resort Fees."""

# 3 candidate hooks drafted per Rule 17:
# A) "Why do hotels still charge $42 resort fees after the 2025 FTC rule?" (good, a bit dry)
# B) "A $120 hotel room turns into $189 at checkout. And the real reason isn't Wi-Fi." (SHARPEST — picked!)
# C) "Hotels make billions from one hidden line on your bill." (too generic)

LONG_LINES = [
    # 0:00 - 0:16 Cold Open (frame 0 shock + open loop + stakes)
    ("open_shock", "surprised", 0.25,
     "You click a one hundred twenty dollar hotel room. Hit checkout. And suddenly the bill is one hundred eighty nine.",
     "$120 ROOM -> $189 AT CHECKOUT"),
    ("open_ftc", "curious", 0.30,
     "Wait, didn't the Federal Trade Commission ban hidden hotel fees in May twenty twenty five? [sigh] Not quite.",
     "FTC RULE (MAY 2025): NOT A BAN"),
    ("open_loop", "serious", 0.38,
     "Hotels can still charge forty two dollar resort fees every single night. And the real reason they do it has nothing to do with the pool.",
     "THE REAL REASON ISN'T THE POOL"),

    # Chapter 1: Anatomy of the $189 Folio
    ("folio_base", "calm", 0.32,
     "Let's audit a real checkout receipt line by line. First, the advertised base room rate: one hundred twenty dollars.",
     "LINE 1: BASE ROOM RATE ($120)"),
    ("folio_resort", "surprised", 0.30,
     "Line two: a mandatory forty two dollar destination fee. Sometimes they call it a resort fee, an urban fee, or an amenity fee.",
     "LINE 2: DESTINATION FEE (+$42)"),
    ("folio_perks", "amused", 0.32,
     "What does forty two dollars a night buy you? [chuckle] Wi-Fi, access to the gym, and two bottles of water that cost the hotel about two bucks.",
     "WI-FI + GYM + 2 WATERS (~$2 COST)"),
    ("folio_tax", "serious", 0.34,
     "Line three: state and city occupancy taxes. At sixteen point seven percent, that adds another twenty seven dollars, pushing your total to one eighty nine.",
     "LINE 3: LODGING TAXES (+$27 -> $189)"),
    ("folio_tax_twist", "curious", 0.36,
     "And here's the sneaky part. In most US cities, you don't just pay tax on the room. You also pay hotel tax on top of the resort fee.",
     "TAXED ON THE ROOM AND THE FEE"),

    # Chapter 2: The Booking-Site Loophole (Follow the Money!)
    ("ota_setup", "curious", 0.32,
     "So why not just list the room at one sixty two and drop the fee? Follow the money to the booking sites.",
     "WHY NOT JUST CHARGE $162?"),
    ("ota_cut", "serious", 0.34,
     "When you book through Expedia or Booking dot com, the hotel hands over fifteen to twenty five percent of the room rate in commission.",
     "BOOKING SITES TAKE 15% TO 25%"),
    ("ota_math", "curious", 0.32,
     "On a one hundred sixty two dollar room at twenty percent, the booking site takes thirty two dollars and forty cents.",
     "$162 ROOM -> $32.40 COMMISSION"),
    ("ota_loophole", "surprised", 0.36,
     "Now split that exact same price into a one twenty room plus a forty two dollar resort fee. On sites that don't commission resort fees, the cut drops to twenty four dollars.",
     "$120 + $42 FEE -> $24.00 COMMISSION"),
    ("ota_scale", "serious", 0.38,
     "That's eight dollars and forty cents saved per night. Multiply that across a five hundred room hotel for three hundred nights, and one property keeps over one point two million dollars a year.",
     "500 ROOMS x 300 NIGHTS = $1.26M/YR"),
    ("ota_pushback", "calm", 0.34,
     "Booking dot com eventually caught on and started charging commission on resort fees too. Expedia didn't, but started pushing high-fee hotels lower in search results.",
     "BOOKING.COM NOW COMMISSIONS FEES"),

    # Chapter 3: The May 2025 FTC Rule — What Changed?
    ("ftc_rule", "curious", 0.32,
     "Then in May twenty twenty five, the FTC's Unfair or Deceptive Fees Rule went into effect across the United States.",
     "FTC JUNK FEE RULE: MAY 12, 2025"),
    ("ftc_truth", "amused", 0.34,
     "Everyone thought resort fees were dead. [chuckle] Nope. The rule only forces hotels to show mandatory fees upfront in the total price. It never banned the fee itself.",
     "UPFRONT DISCLOSURE — STILL LEGAL"),
    ("ftc_avg", "calm", 0.32,
     "In twenty twenty six, NerdWallet tracked one hundred sixty US hotels and found resort fees still average thirty three dollars a night, and easily top fifty dollars in Las Vegas and New York.",
     "2026 AVG: $33/NIGHT ($50+ IN VEGAS/NYC)"),

    # Chapter 4: Taxes & Rising Hotel Costs
    ("tax_cities", "curious", 0.32,
     "Meanwhile, cities love hotel taxes because tourists can't vote in local elections. Combined lodging taxes now hit fifteen percent in parts of Texas and nearly nineteen percent in Hawaii.",
     "LOCAL TAXES: 15% TX TO ~19% HI"),
    ("costs_why", "calm", 0.34,
     "To be fair to hotel owners, their own bills exploded too. According to PwC, US hotel property insurance jumped one hundred eleven percent between twenty nineteen and twenty twenty five, and utilities rose twenty eight percent.",
     "HOTEL INSURANCE +111% (2019-2025)"),
    ("parking_trap", "surprised", 0.34,
     "And notice what the FTC rule still doesn't include in the upfront price: optional add-ons like overnight parking, which runs thirty five to sixty five dollars a night in major cities.",
     "PARKING ADD-ON: +$35 TO $65/NIGHT"),

    # Chapter 5: Where Every Dollar of Your $189 Goes
    ("split_all", "serious", 0.34,
     "So on that one hundred eighty nine dollar checkout bill, here is where every dollar actually lands.",
     "WHERE EVERY DOLLAR OF $189 GOES"),
    ("split_bars", "calm", 0.34,
     "About ninety six dollars covers the hotel's staff, mortgage, utilities, and insurance. Twenty four dollars goes to the booking site. Twenty seven goes to state and city tax. And forty two dollars sits in the resort fee bucket at near pure margin.",
     "$96 OPS | $24 OTA | $27 TAX | $42 FEE"),
    ("takeaway", "warm", 0.36,
     "Next time you book, compare the final checkout total including parking, and check the hotel's own direct site. Sometimes loyalty sign-up waives the fee or beats the booking app.",
     "ALWAYS COMPARE FINAL TOTAL + PARKING"),

    # End Card Cliffhanger -> Ep 3
    ("end_tease", "curious", 0.30,
     "Next episode on The Real Receipt: how a sixty five dollar concert ticket turns into one hundred four dollars before you even enter the stadium. Subscribe and follow the money.",
     "EP 3: $65 TICKET -> $104 AT CHECKOUT"),
]

# Tight 24-second YouTube Short (Rule 20: 18-26s, fast 1.8s visual cuts!)
SHORT_LINES = [
    ("s_hook", "surprised", 0.16,
     "A one twenty hotel room just turned into one eighty nine at checkout.",
     "$120 ROOM -> $189 BILL"),
    ("s_fees", "serious", 0.16,
     "Forty two bucks for a mandatory resort fee, plus twenty seven in city taxes.",
     "+$42 RESORT FEE | +$27 TAX"),
    ("s_loophole", "curious", 0.18,
     "Why not just list the room at one sixty two? Because booking sites take up to twenty five percent commission on room rates, not always on resort fees.",
     "THE 25% BOOKING-SITE LOOPHOLE"),
    ("s_scale", "surprised", 0.18,
     "One five hundred room hotel can keep over one point two million dollars a year from that split alone.",
     "$1.26 MILLION/YR KEPT BY ONE HOTEL"),
    ("s_end", "warm", 0.16,
     "Full receipt audit is linked below. Subscribe and follow the money.",
     "FULL AUDIT LINKED BELOW"),
]

# Tight 24-second Spoken-Hook Facebook Reel (Rule 20: 3s spoken hook + upbeat groove!)
REEL_HOOK_LINE = (
    "r_hook", "surprised", 0.12,
    "A one twenty hotel room just hit one eighty nine at checkout. Here is the exact loophole.",
    "$120 ROOM -> $189 AT CHECKOUT"
)
