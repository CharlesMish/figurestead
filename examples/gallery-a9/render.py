"""Run from the repository root with the published wheel installed."""
import json, threading, os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from importlib.metadata import version
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import figurestead as fs
from figurestead.extensions.matrix import categorical_matrix
from playwright.sync_api import sync_playwright

assert version('figurestead')=='0.9.0a9'
assert json.loads(Path('package/package.json').read_text())['version']=='0.9.0-alpha.9'
mpl.rcParams['svg.hashsalt']='bridge-a9'
out=Path('site/published-a9-alpha9')
d=json.loads((out/'fixture.json').read_text())
names,hours,rows=d['stations'],d['hours'],d['values']
cells,x,y,groups,ids=[],[],[],[],[]
samples=[]
for name,row in zip(names,rows,strict=True):
    sample=[]
    for h,v in zip(hours,row,strict=True):
        cell=dict(x=f'{h:02}',y=name,value=v)
        if v is None:
            cell['status']='missing'
        elif [name,h]==d['insufficient']:
            cell.update(status='insufficient',value=None)
        else:
            cell['label']=f'{v:+}' if v else '0'
            sample.append(v)
            x.append(h)
            y.append(v)
            groups.append(name)
            ids.append(f'{name[0]}{h:02}')
        cells.append(cell)
    samples.append(sample)
assert len(y)==30
def save(key,pair):
    fig,ax=pair
    fig.set_size_inches(8.4,5.2)
    fs.save_figure(fig,out/(key+'.png'),dpi=120)
    fs.save_figure(fig,out/(key+'.svg'),metadata={'Date':None})
    plt.close(fig)
spec=fs.PlotSpec
save('matrix',categorical_matrix(dict(xCategories=[f'{h:02}' for h in hours],yCategories=names,
    valueScale=dict(domain=d['domain'],label='Temperature (°C)'),cells=cells),
    diverging_center=0,spec=spec('Deck temperature by station',xlabel='Hour (UTC)')))
save('line',fs.line(hours,[[float('nan') if v is None else v for v in row] for row in rows[:2]],
    labels=names[:2],spec=spec('South offline at noon','', 'Hour (UTC)','Temperature (°C)')))
table=fs.scatter_membership(x,y,row_ids=ids,series=groups)
path=out/'membership.json'
path.write_text(json.dumps(table,indent=2,allow_nan=False)+'\n')
fs.validate_scatter_membership(json.loads(path.read_text()),x,y,row_ids=ids,series=groups)
save('scatter',fs.scatter(x,y,series=groups,spec=spec('Where readings coincide',xlabel='Hour (UTC)',ylabel='Temperature (°C)')))
save('ecdf',fs.ecdf(samples,labels=names,spec=spec('Fraction at or below each temperature',xlabel='Temperature (°C)',ylabel='Cumulative fraction')))
save('strip',fs.strip_summary(groups,y,order=names,seed=42,spec=spec('Temperature spread by station',ylabel='Temperature (°C)')))
with ThreadingHTTPServer(('127.0.0.1',0),SimpleHTTPRequestHandler) as server, sync_playwright() as p:
    threading.Thread(target=server.serve_forever,daemon=True).start()
    browser=p.chromium.launch(executable_path=os.getenv("CHROMIUM"))
    page=browser.new_page()
    page.on('pageerror',lambda e: print(e,flush=True))
    page.goto(f'http://127.0.0.1:{server.server_port}/examples/gallery-a9/canvas.html')
    page.wait_for_selector('html[data-figurestead-ready]',timeout=3500)
    page.locator('canvas').screenshot(path=out/'browser.png')
    (out/'browser.svg').write_text(page.evaluate('galleryExample.svg'))
    print(browser.version)
    browser.close()
    server.shutdown()
