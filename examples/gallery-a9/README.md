# A winter day on the bridge

Six views of a synthetic fixture for Python 0.9.0a9 and @figurestead/web 0.9.0-alpha.9. No field measurements. The browser example uses the extracted npm archive through its module entry and Ultraviolet Laboratory JSON. Python uses Slipware. These examples do not qualify a theme or assert pixel parity.

From a fresh checkout, create an empty working directory outside the checkout. Run these commands there with ROOT set to the absolute checkout path.

```sh
mkdir -p examples site/published-a9-alpha9
cp -R "$ROOT/examples/gallery-a9" examples/
cp "$ROOT/site/published-a9-alpha9/fixture.json" site/published-a9-alpha9/
cp "$ROOT"/release/python/0.9.0a9/dist/*.whl .
cp "$ROOT"/release/npm/0.9.0-alpha.9/dist/*.tgz .
grep -E '\.(whl|tgz)$' "$ROOT/release/reviews/0.9.0a9-web-alpha.9.SHA256SUMS.txt" | sha256sum -c -
tar xzf figurestead-web-0.9.0-alpha.9.tgz
python3.12 -m venv .venv
. .venv/bin/activate
pip install ./*.whl matplotlib==3.10.8 numpy==2.3.5 playwright==1.62.0 pillow==13.0.0
python -m playwright install chromium
python examples/gallery-a9/render.py
```

Set CHROMIUM to a local executable to override Playwright's browser. Capture used Linux, Python 3.12.16 and Chromium 151.0.7922.34. Fonts, dependencies and browser versions can change bytes. The manifest records the original capture.

South at noon has no reading. West at noon has a provisional 2 °C based on too few samples. The matrix marks these separately and neither enters the 30 accepted observations. Both line examples use only North and South. Membership IDs concatenate station initial and two-digit UTC hour. Strips use seed 42. ECDF denominators are 8, 7, 8 and 7 in station order. The two lines share a time grid with a gap in South only. No interpolation or fit is applied.
