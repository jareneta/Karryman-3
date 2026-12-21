"""Karryman · ¿qué parte de las acciones de Tiingo (activas y deslistadas) tiene CIK en la SEC por ticker? (medición; no descarga precios). Requiere SEC_CONTACT."""
import json
import os
import sys

import pandas as pd

import sec_fundamentals as sec
import tiingo_limits as tl
import tiingo_probe as tp


def main():
    info, st = tp.lista()
    cu = tl.common_universe(st)
    cmap = sec.cik_map(sec.RateLimiter(8))
    cu = cu.assign(cik=cu['ticker'].str.upper().map(cmap))
    cu['mapeada'] = cu['cik'].notna()
    out = {'commit': os.environ.get('GITHUB_SHA'), 'universo_comun': int(len(cu)), 'activas_con_cik_pct': round(float(cu[cu.activa].mapeada.mean() * 100), 1),
           'inactivas_con_cik_pct': round(float(cu[~cu.activa].mapeada.mean() * 100), 1)}
    ina = cu[~cu.activa]
    out['inactivas_con_cik_por_ano_fin'] = {str(k): round(float(g.mapeada.mean() * 100), 1) for k, g in ina.groupby(ina['end'].dt.year) if k >= 2010}
    out['inactivas_n_por_ano_fin'] = {str(k): int(len(g)) for k, g in ina.groupby(ina['end'].dt.year) if k >= 2010}
    print('RESUMEN_COBERTURA_SEC ' + json.dumps(out), flush=True)
    path = sys.argv[1] if len(sys.argv) > 1 else 'data/v24_cobertura_sec.json'
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    json.dump(out, open(path, 'w'), indent=1)


if __name__ == '__main__':
    main()
