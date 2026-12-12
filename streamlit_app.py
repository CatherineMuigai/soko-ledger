"""Soko Ledger: compare a basket including the cost of the trip."""
import csv
from pathlib import Path
import streamlit as st
from ledger import PRODUCTS, basket, compare, historical, per_kg
from transport_threshold import break_even_trip_for_b

st.set_page_config(page_title="Soko Ledger", page_icon="🧺", layout="wide")
st.caption("SOKO LEDGER  /  KENYA MARKET BASKET")
st.title("The cheapest basket isn’t always the cheapest trip.")
st.write("Compare the same stock list in two places, including what it costs to get there.")
datafile = Path(__file__).parent / "data" / "market_prices.csv"
@st.cache_data
def load_rows(path):
    with open(path, encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))
rows = load_rows(datafile) if datafile.exists() else []
choices = ["Historical snapshot", "My quotes"] if rows else ["My quotes"]
mode = st.radio("Price source", choices, horizontal=True)
manual = mode == "My quotes"
products = list(PRODUCTS)
if not manual:
    st.info("Historical observations, not today's quotes. Trip costs are yours to enter. Compare like-for-like prices from the same month.")
    c1,c2 = st.columns(2)
    months = sorted({r["month"] for r in rows}, reverse=True)
    month=c1.selectbox("Month", months, index=months.index("2025-12") if "2025-12" in months else 0)
    month_rows=[r for r in rows if r["month"]==month]
    price_type=c2.selectbox("Price type",sorted({r["price_type"] for r in month_rows}))
    sched=[r for r in month_rows if r["price_type"]==price_type]
    markets=sorted({r["market"] for r in sched})
    # Show places with both starter items first; incomplete markets remain selectable.
    ordered=sorted(markets,key=lambda m:(not {"Maize","Beans"}.issubset({x["product"] for x in sched if x["market"]==m}),m))
    markets=ordered
    a,b=st.columns(2)
    names=[a.selectbox("Market A",markets),b.selectbox("Market B",markets,index=min(1,len(markets)-1))]
    if names[0]==names[1]:
        st.warning("Choose two different markets.")
        st.stop()
else:
    st.info("Enter quotes you've actually received, or try the fictional starter quotes. Use the same grade and price type for both markets.")
    a,b=st.columns(2)
    names=[a.text_input("Market A name","Market A").strip() or "Market A",
           b.text_input("Market B name","Market B").strip() or "Market B"]

left,right=st.columns(2)
with left:
    st.subheader("Your stock list")
    qty={p:st.number_input(f"{p}, kg",min_value=0.0,max_value=10000.0,
              value=float(q),step=0.5,key="qty_"+p)
         for p,q in zip(products,[5,3,0])}
    st.subheader("Transport")
    trips=[st.number_input(label,min_value=0,max_value=1000000,value=initial,key=f"trip{i}")
           for i,(label,initial) in enumerate(zip(["Market A round trip, KSh","Market B round trip, KSh"],[60,220]))]
    prices=[{},{}]
    evidence=[]
    if manual:
        with st.expander("Quotes and package sizes", expanded=True):
            st.caption("Enter zero when no quote is available. A 90 kg sack and a 1 kg quote are converted to the same basis.")
            for p,example in zip(products,[(55,48),(118,107),(63,60)]):
                st.markdown(f"**{p}**")
                cols=st.columns(2)
                for i,col in enumerate(cols):
                    lab="A" if i==0 else "B"
                    price=col.number_input(f"{lab} quote (KSh)",min_value=0.0,max_value=1e7,value=float(example[i]),key=f"price{p}{i}")
                    kg=col.number_input(f"{lab} package weight (kg)",min_value=0.01,max_value=1000.0,value=1.0,key=f"kg{p}{i}")
                    rate=per_kg(price,kg) if price else None
                    prices[i][p]=rate
                    if qty[p]: evidence.append({"Market":names[i],"Item":p,"KSh/kg":f"{rate:.2f}" if rate is not None else "Missing","Basis":f"KSh {price:g} / {kg:g} kg" if rate is not None else "No quote"})
    else:
        for i,name in enumerate(names):
            for p in products:
                rate=historical(sched,name,month,price_type,p)
                prices[i][p]=rate
                if qty[p]:
                    used=[r for r in sched if r["market"]==name and r["product"]==p]
                    evidence.append({"Market":name,"Item":p,"KSh/kg":f"{rate:.2f}" if rate is not None else "Missing","Basis":f"{len(used)} observation(s), {month} {price_type.lower()}"})
with right:
    st.subheader("Basket + transport")
    if not any(qty.values()):
        st.warning("Add at least one item to compare.")
        st.stop()
    result=[basket(qty, prices[i], trips[i]) for i in range(2)]
    decision=compare(*result)
    if decision["winner"] is None:
        st.warning("No ranking: one or both markets are missing a price for this basket.")
    elif decision["winner"]=="tie":
        st.success("Both markets cost the same including transport.")
    else:
        idx=0 if decision["winner"]=="A" else 1
        st.success(f"{names[idx]} costs KSh {decision['saving']:,.2f} less including transport.")
        if decision["flipped"]:
            st.caption("The market with the cheaper basket lost once the trip was included.")
    threshold = break_even_trip_for_b(*result)
    if threshold is not None:
        with st.expander("What would make Market B cheaper?"):
            if threshold < 0:
                st.write(f"{names[1]} would still cost more even with a free trip. Its stock alone costs KSh {-threshold:,.2f} more than {names[0]}'s total.")
            elif threshold == 0:
                st.write(f"{names[1]} would tie only with a free trip. Any positive trip cost makes it more expensive.")
            else:
                st.write(f"{names[1]} ties at a round-trip cost of KSh {threshold:,.2f}. Below that, {names[1]} is cheaper. Above it, {names[0]} is cheaper.")
            st.caption(f"Same basket and prices, with {names[0]}'s trip held fixed.")
    display=[]
    for name,b in zip(names,result):
        fmt=lambda n:f"KSh {n:,.2f}" if n is not None else "Not comparable"
        display.append({"Market":name,"Basket":fmt(b.subtotal),"Trip":fmt(b.trip),"Total":fmt(b.total),"Missing":", ".join(b.missing) or "None"})
    st.table(display)
    with st.expander("Show the evidence",expanded=True):
        st.table(evidence)
        if not manual:
            sources=[r for r in sched if r["market"] in names and qty[r["product"]]]
            st.dataframe([{ "Market":r["market"], "Observation":r["source_date"], "Product":r["source_commodity"],
                "Reported pack":r["source_unit"], "Reported KSh":r["source_price_kes"]} for r in sources],
                hide_index=True)
    if not manual:
        with st.expander("Look back at the price trend"):
            import pandas as pd
            product=st.selectbox("Item for trend",products)
            history=[r for r in rows if r["market"] in names and r["product"]==product and r["price_type"]==price_type]
            if history:
                frame=pd.DataFrame([{"Month":r["month"],"Market":r["market"],"KSh/kg":float(r["kes_per_kg"])} for r in history])
                med=frame.pivot_table(index="Month",columns="Market",values="KSh/kg",aggfunc="median")
                axis = pd.period_range(med.index.min(), med.index.max(), freq="M").astype(str)
                st.line_chart(med.reindex(axis))
                st.caption("Gaps are missing observations, not zero prices. The table shows the months used.")
                st.dataframe(med, width="stretch")
            else:
                st.info("No comparable data for this item and price type.")
    if not manual:
        st.markdown("[World Food Programme data via HDX](https://data.humdata.org/dataset/wfp-food-prices-for-kenya)")
        st.caption("The app uses a frozen subset, not a live feed. No current availability, quality, or travel-cost claim is made.")
st.divider()
st.caption("Portfolio project by Catherine Muigai · Basket analysis, not a marketplace.")
