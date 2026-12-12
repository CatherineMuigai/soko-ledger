# Soko Ledger

[Open the live demo](https://cate-soko-ledger.streamlit.app/)

Which market costs less after the trip? Soko Ledger compares the same stock basket using market prices, quantities and a round-trip estimate. It shows the numbers behind the recommendation and refuses to rank incomplete baskets.

## Run on Windows

1. Clone or download this repository and open a terminal in the `soko-ledger` folder.
2. Use Python 3.12: `py -3.12 -m pip install -r requirements.txt`.
3. Start the app: `py -3.12 -m streamlit run streamlit_app.py`.
4. Open the local address the terminal prints. The app needs no account or key. After dependencies are installed it can run offline.

On Linux or Mac, use the equivalent Python 3.12 interpreter. Run the test suite with `python -m unittest -v`.

## Try two paths

- Historical snapshot: use December 2025 retail (default). The two default markets have quotes for both starter items. Inspect the evidence for the original package size, price and observation date.
- My quotes: add 2 kg of potatoes. With the fictional starter quotes, Market A initially costs KSh 86 less. The break-even panel shows that B ties at a KSh 134 round trip. Set Market B’s trip to KSh 100 and Market B costs KSh 34 less. Set Market B’s maize quote to 0 and the app stops ranking because that quote is missing.

## Source and limits

Frozen sample of 775 WFP observations from 176 market IDs, January 2024 through February 2026 (not every market every month). Source: World Food Programme, *Kenya – Food Prices*, via the Humanitarian Data Exchange, CC BY-IGO. A pinned Electric Sheep Africa parquet mirror was used because the direct CSV could not be fetched reliably. See `data/source.json` for source URLs, mirror commit and checksums. No endorsement is implied.

The historical mode keeps only KES rows explicitly flagged actual and treats each exact source commodity as its own product. A KG or labelled KG package converts to KSh/kg. Retail and wholesale are never mixed. For multiple observations of the same product, market, month and price type, the app uses the median. A reported price is not necessarily a quote you can get today. Missing means unknown, not zero. Do not assume a partial basket would be the cheapest full basket.

The prototype does not model delivery, inventory, product quality, or store availability. Manual prices and travel are illustrative until replaced by the viewer. No chatbot or claims of live market prices are included.

## Rebuild the data

Install pyarrow separately for rebuilding (not needed to run the app). From the mirror revision recorded in the source manifest, download both parquet splits. Run `python build_snapshot.py train-00000-of-00001.parquet test-00000-of-00001.parquet`. The input hashes and the output CSV hash are pinned in the manifest.
