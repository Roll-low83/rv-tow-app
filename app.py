import streamlit as st
import math

st.set_page_config(page_title="Bobby Combs RV Sales Tool", page_icon="🚐", layout="wide")

TRAILERS = {
    "Apex Nano 228BHS": {"price":30980,"dry":4632,"gvwr":6000,"sleeps":7,"type":"Family bunkhouse","keywords":"bunkhouse family kids half-ton lightweight","pitch":"Best first show for half-ton families."},
    "Freedom Express 21SE": {"price":28980,"dry":4672,"gvwr":6000,"sleeps":7,"type":"First-time family","keywords":"bunkhouse family value half-ton","pitch":"Great value family trailer with safer half-ton numbers."},
    "Freedom Express 22MLS": {"price":30980,"dry":5602,"gvwr":7000,"sleeps":4,"type":"Couples coach","keywords":"couples living room premium half-ton","pitch":"Strong couples coach with better living space."},
    "Apex Ultra Lite 242BARV": {"price":31980,"dry":5772,"gvwr":7000,"sleeps":4,"type":"Outdoor bar / tailgate","keywords":"bar outdoor kitchen tailgate couples","pitch":"Memorable outdoor bar floorplan."},
    "Freedom Express 252RBS": {"price":34980,"dry":6016,"gvwr":7600,"sleeps":5,"type":"Rear bath couples+","keywords":"rear bath couples outdoor kitchen","pitch":"Upgrade couples coach with a bigger bathroom feel."},
    "Apex Ultra Lite 291TBSS": {"price":36902,"dry":6090,"gvwr":7600,"sleeps":9,"type":"Large family bunkhouse","keywords":"bunkhouse family large sleeps kids","pitch":"Bigger family option, verify payload carefully."},
    "Freedom Express 320BHDS": {"price":44980,"dry":7734,"gvwr":9500,"sleeps":8,"type":"Big bunkhouse","keywords":"big bunkhouse family double slide","pitch":"Big family trailer; 2500 truck preferred."},
    "Puma 28BHSS": {"price":32980,"dry":7400,"gvwr":9600,"sleeps":10,"type":"Value bunkhouse","keywords":"puma bunkhouse value payment family","pitch":"Payment-focused family bunkhouse."},
    "Puma Camping Edition": {"price":24980,"dry":5000,"gvwr":6500,"sleeps":5,"type":"Budget camper","keywords":"budget payment value camping edition","pitch":"Best for payment-first buyers."},
}

def payment(amount, apr, months):
    r = apr / 100 / 12
    if amount <= 0:
        return 0
    if r == 0:
        return amount / months
    return amount * (r * (1 + r) ** months) / ((1 + r) ** months - 1)

def payload_available(payload, adults, teens, kids, small, cargo, hitch):
    people = adults*220 + teens*170 + kids*100 + small*60
    return payload - people - cargo - hitch, people

def status_from_margin(margin):
    if margin >= 300: return "🟢 Strong Match"
    if margin >= 100: return "🟢 Acceptable"
    if margin >= 0: return "🟡 Close — Verify"
    return "🔴 Not Recommended"

st.title("🚐 Bobby Combs RV Sales Tool")

tabs = st.tabs(["Tow Check", "Trailer Finder", "Payment Estimator", "Inventory Search", "Sales Trainer"])

with tabs[0]:
    st.header("Tow Check")
    col1, col2 = st.columns(2)
    with col1:
        payload = st.number_input("Yellow sticker payload", min_value=0, value=1650)
        adults = st.number_input("Adults", min_value=0, value=2)
        teens = st.number_input("Teens", min_value=0, value=0)
        kids = st.number_input("Kids", min_value=0, value=2)
        small = st.number_input("Small children", min_value=0, value=0)
    with col2:
        cargo = st.number_input("Truck cargo lbs", min_value=0, value=250)
        hitch = st.number_input("Weight distribution hitch lbs", min_value=0, value=100)
        selected = st.selectbox("Trailer", list(TRAILERS.keys()))
        tongue_pct = st.slider("Tongue weight %", 10, 15, 13)

    rv = TRAILERS[selected]
    available, people = payload_available(payload, adults, teens, kids, small, cargo, hitch)
    tongue = rv["gvwr"] * tongue_pct / 100
    margin = available - tongue

    st.metric("Passenger estimate", f"{people:,.0f} lbs")
    st.metric("Available for tongue weight", f"{available:,.0f} lbs")
    st.metric("Estimated tongue weight", f"{tongue:,.0f} lbs")
    st.subheader(status_from_margin(margin))
    st.write(f"Payload margin: **{margin:,.0f} lbs**")

with tabs[1]:
    st.header("Trailer Finder")
    family = st.number_input("Total people camping", min_value=1, value=4)
    truck = st.selectbox("Truck class", ["1500 / half-ton", "2500 / 3/4-ton", "3500 / 1-ton"])
    budget = st.number_input("Max budget", min_value=0, value=35000, step=1000)
    style = st.selectbox("Camping style", ["Weekend", "Long vacation", "Full-time", "Toy hauler / toys", "Budget/payment buyer"])

    st.subheader("Recommended")
    results = []
    for name, rv in TRAILERS.items():
        score = 0
        if rv["price"] <= budget: score += 2
        if rv["sleeps"] >= family: score += 2
        if truck.startswith("1500") and rv["gvwr"] <= 7000: score += 2
        if truck.startswith("2500") and rv["gvwr"] <= 9600: score += 2
        if "Budget" in style and ("budget" in rv["keywords"] or "payment" in rv["keywords"]): score += 3
        if family >= 5 and "bunkhouse" in rv["keywords"]: score += 3
        if family <= 3 and "couples" in rv["keywords"]: score += 3
        results.append((score, name, rv))
    results.sort(reverse=True)

    for score, name, rv in results[:5]:
        st.expander(f"{name} — {rv['type']} — ${rv['price']:,.0f}").write(
            f"{rv['pitch']}\n\nDry: {rv['dry']:,} lbs | GVWR: {rv['gvwr']:,} lbs | Sleeps: {rv['sleeps']}"
        )

with tabs[2]:
    st.header("Payment Estimator")
    selected2 = st.selectbox("Trailer price auto-fill", list(TRAILERS.keys()), key="pay_trailer")
    price = st.number_input("Selling price", value=TRAILERS[selected2]["price"], step=500)
    down = st.number_input("Down payment", value=3000, step=500)
    trade = st.number_input("Trade equity", value=0, step=500)
    tax_fee = st.number_input("Estimated tax/fees", value=2500, step=250)
    apr = st.slider("APR", 4.0, 18.0, 8.99)
    amount = price + tax_fee - down - trade
    st.metric("Estimated amount financed", f"${amount:,.0f}")

    for months in [84, 120, 144, 180, 240]:
        st.write(f"**{months} months:** ${payment(amount, apr, months):,.0f}/mo")

with tabs[3]:
    st.header("Inventory Search")
    q = st.text_input("Search bunkhouse, couples, rear bath, payment, bar, puma...")
    for name, rv in TRAILERS.items():
        haystack = f"{name} {rv['type']} {rv['keywords']}".lower()
        if not q or q.lower() in haystack:
            st.write(f"**{name}** — {rv['type']} — ${rv['price']:,.0f} — Dry {rv['dry']:,} lbs — Sleeps {rv['sleeps']}")

with tabs[4]:
    st.header("Sales Trainer")
    selected3 = st.selectbox("Pick unit", list(TRAILERS.keys()), key="trainer")
    rv = TRAILERS[selected3]
    st.subheader(selected3)
    st.write(f"**Sales angle:** {rv['pitch']}")
    st.write(f"**Customer type:** {rv['type']}")
    st.write("**Top talking points:**")
    st.write("- Match the floorplan to how they camp.")
    st.write("- Verify payload using the yellow door sticker.")
    st.write("- Use GVWR for the safer towing estimate.")
    st.write("**Common objection response:**")
    st.info("If they say it feels small, explain that lighter trailers protect the truck payload and most camping time is spent outside.")
