"""Build the small WFP demo snapshot from pinned source parquet train/test files."""
import csv, hashlib, json, re, sys
from pathlib import Path
from collections import Counter
import pyarrow.parquet as pq
from ledger import per_kg

SOURCE = "https://data.humdata.org/dataset/wfp-food-prices-for-kenya"
MIRROR = "https://huggingface.co/datasets/electricsheepafrica/africa-wfp-food-prices-for-kenya"
REVISION = "9aa29614c626c5dd9e01f3db423f7b6f41d76fb6"
PRODUCTS = {"Maize (white, dry)":"Maize", "Beans":"Beans", "Potatoes (Irish, white)":"Potatoes"}
FIELDS = ["month","market","market_id","price_type","product","source_commodity","source_date","source_unit","source_price_kes","kes_per_kg"]

def build(paths, target):
    rows, counts=[],Counter()
    seen=set()
    for path in paths:
        for r in pq.read_table(path).to_pylist():
            counts["source_rows"]+=1
            date=r["date"]
            if (not date or date.year<2024 or r["currency"]!="KES" or r["priceflag"]!="actual"
                or r["pricetype"] not in ("Retail","Wholesale") or r["commodity"] not in PRODUCTS
                or not r["market"] or not r["market_id"]):
                continue
            match=re.fullmatch(r"(?:(\d+) )?KG",r["unit"] or "")
            price=r["price"]
            if not match or price is None or not price>0: continue
            kg=int(match.group(1) or 1)
            row=(date.strftime("%Y-%m"),r["market"],r["market_id"],r["pricetype"],PRODUCTS[r["commodity"]],r["commodity"],date.strftime("%Y-%m-%d"),r["unit"],str(price),str(per_kg(price,kg)))
            if row not in seen: rows.append(row);seen.add(row)
            else: counts["exact_duplicates_removed"]+=1
    rows.sort()
    if not rows: raise ValueError("Snapshot is empty")
    target.mkdir(parents=True,exist_ok=True)
    with (target/"market_prices.csv").open("w",newline="",encoding="utf-8") as f:
        out=csv.writer(f);out.writerow(FIELDS);out.writerows(rows)
    info=dict(source=SOURCE,provider="World Food Programme via HDX", upstream_license="Creative Commons Attribution for Intergovernmental Organisations (CC BY-IGO)",
              mirror=MIRROR,mirror_revision=REVISION,source_format="parquet",
              files=[dict(name=Path(p).name,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest()) for p in paths],
              input_rows=counts["source_rows"], exact_duplicates_removed=counts["exact_duplicates_removed"],
              retained_rows=len(rows),months=sorted({r[0] for r in rows}),markets=len({r[2] for r in rows}),
              csv_sha256=hashlib.sha256((target/"market_prices.csv").read_bytes()).hexdigest())
    (target/"source.json").write_text(json.dumps(info,indent=2)+"\n")
    print(info["retained_rows"], info["markets"], info["months"][0], info["months"][-1])
if __name__=="__main__":
    if len(sys.argv)!=3: raise SystemExit("Pass both pinned parquet files: train then test")
    build(sys.argv[1:], Path(__file__).parent/"data")
