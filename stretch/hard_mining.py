"""Compare equal-sized random and uncertain subsets: python -m stretch.hard_mining."""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from lib.io import load_pack, write_json
from lib.model import train_detector_head
from starter import label_trust
from stretch.tune_trust import ROOT, prepared, sweep


def main():
    pack = load_pack(ROOT / 'data/my_data')
    R = pack.real
    trust, _ = label_trust.filter_label_trust(pack.gen)
    X, y = prepared(pack, trust)
    val = R['honest_val_mask'].astype(bool)
    base = train_detector_head(R['emb'][~val], R['label'][~val])
    distance = np.abs(base.predict_proba(X) - .5)
    k = len(y) // 2
    hard = np.lexsort((np.arange(len(y)), distance))[:k]
    random = np.random.default_rng(42).choice(len(y), k, replace=False)
    output = {'mshv': pack.meta['mshv'], 'pool_size': len(y), 'subset_size': k,
              'random_seed': 42, 'random': sweep(pack, X[random], y[random]),
              'hard': sweep(pack, X[hard], y[hard])}
    write_json(ROOT / 'stretch/hard_mining_results.json', output)
    fig, axes = plt.subplots(1, 2, figsize=(9, 4))
    for name in ('random', 'hard'):
        rows = output[name]['sweep']
        for ax, metric in zip(axes, ('night_rain_recall', 'day_clear_f1')):
            ax.plot([r['alpha'] for r in rows], [r[metric] for r in rows], 'o-', label=name)
            ax.set(xlabel='Synthetic weight alpha', ylabel=metric, ylim=(0, 1.02))
            ax.grid(alpha=.2)
            ax.legend()
    fig.tight_layout()
    fig.savefig(ROOT / 'stretch/hard_mining.png', dpi=140)
    plt.close(fig)
    print({name: output[name]['selection'] for name in ('random', 'hard')})


if __name__ == '__main__':
    main()
