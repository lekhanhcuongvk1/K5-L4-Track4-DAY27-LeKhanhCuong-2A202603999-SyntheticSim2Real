"""Tune trust thresholds using only audited labels; run with python -m stretch.tune_trust."""
from pathlib import Path
import numpy as np
from lib.io import load_pack, write_json
from lib.model import train_detector_head
from starter import audit, curation, label_trust, mixing, sim_adapt

ROOT = Path(__file__).resolve().parents[1]


def prepared(pack, trust):
    R, G, S = pack.real, pack.gen, pack.sim
    val = R['honest_val_mask'].astype(bool)
    keep, _ = curation.dedup_and_decontaminate(G['emb'], trust, R['emb'][val])
    sx, sy, _ = sim_adapt.sanitize_sim_pool(S['emb'], S['label'])
    gap = sim_adapt.estimate_real_gap(sx, R['unlabeled_night_rain_emb'])
    sx = sim_adapt.apply_targeted_dr(sx, gap, seed=12)
    return np.vstack([G['emb'][keep], sx]), np.concatenate([G['label'][keep], sy])


def sweep(pack, X, y):
    R = pack.real
    val = R['honest_val_mask'].astype(bool)
    rows = []
    for alpha in (0., .1, .2, .3, .45, .65, .85):
        xm, ym, wm = mixing.make_same_budget_mix(R['emb'][~val], R['label'][~val], X, y, alpha)
        head = train_detector_head(xm, ym, wm)
        m = audit.slice_metrics(R['label'][val], head.predict_proba(R['emb'][val]), R['slice_id'][val])['per_slice']
        rows.append({'alpha': alpha, 'night_rain_recall': m['night_rain']['recall'],
                     'day_clear_f1': m['day_clear']['f1'], 'day_clear_recall': m['day_clear']['recall']})
    return {'sweep': rows, 'selection': mixing.select_mix_ratio(rows, max_day_drop=.04)}


def main():
    pack = load_pack(ROOT / 'data/my_data')
    G = pack.gen
    rows = []
    for iou in np.arange(30, 91, 5) / 100:
        for score in np.arange(20, 91, 5) / 100:
            keep, _ = label_trust.filter_label_trust(G, min_iou=iou, min_score=score)
            quality = label_trust.audit_filter_quality(keep, G['audit_mask'], G['audit_is_clean'])
            rows.append({'min_iou': float(iou), 'min_score': float(score), **quality})
    eligible = [r for r in rows if r['clean_precision_kept'] >= .98]
    if not eligible:
        raise RuntimeError('No threshold meets the audited precision constraint')
    best = min(eligible, key=lambda r: (-r['kept_in_audit'], r['min_iou'], r['min_score']))
    tuned, _ = label_trust.filter_label_trust(G, best['min_iou'], best['min_score'])
    default, _ = label_trust.filter_label_trust(G)
    output = {'mshv': pack.meta['mshv'], 'chosen': best, 'grid': rows,
              'default': sweep(pack, *prepared(pack, default)),
              'tuned': sweep(pack, *prepared(pack, tuned)),
              'default_kept': int(default.sum()), 'tuned_kept': int(tuned.sum())}
    write_json(ROOT / 'stretch/trust_results.json', output)
    print(best)


if __name__ == '__main__':
    main()
