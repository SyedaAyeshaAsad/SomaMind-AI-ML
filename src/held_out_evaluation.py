"""Task 4.5: one-time descriptive evaluation of the frozen held-out partition."""
from pathlib import Path
import json
from datetime import datetime, timezone
import tempfile
import numpy as np
import pandas as pd
from src.final_evaluation_freeze import sha
from src.runtime_compatibility import check_development, check_migration, FREEZE_SHA
from src.preprocessing import prepare_feature_data
from src.clustering_evaluation import (internal_metrics, participant_representation,
                                      transition_counts, _profiles, silhouette_distribution)
from src.anomaly_detection import score_observations
from src.personal_baseline import score_personal_history, summarize_personal_days
from src.personal_baseline_evaluation import audit_history, day_metrics, feature_metrics

KEYS = ['participant_id','date']
FEATURES = ['daily_steps','sleep_score','stress_score']
STATUS = ['not_flagged','flagged','insufficient_history','indeterminate']

def ratio(n,d):
    return float(n/d) if d else np.nan

def compare_flags(days):
    """Only paired determinate personal days enter the 2x2 and Jaccard."""
    a = days.population_flag
    b = days.personal_flag
    if a.isna().any():
        raise ValueError('Population flag unavailable.')
    both = b.notna()
    x, y = a[both].astype(bool), b[both].astype(bool)
    n00, n01, n10, n11 = (int((~x & ~y).sum()), int((~x & y).sum()),
                          int((x & ~y).sum()), int((x & y).sum()))
    matrix = pd.DataFrame([[n00,n01],[n10,n11]],
                          index=pd.Index(['not_flagged','flagged'],name='population'),
                          columns=['personal_not_flagged','personal_flagged'])
    unavailable = ~both
    return matrix, dict(total_days=len(days), paired_days=int(both.sum()),
        unavailable_days=int(unavailable.sum()), both_unflagged=n00, personal_only=n01,
        population_only=n10, both_flagged=n11, agreement=ratio(n00+n11,int(both.sum())),
        flag_jaccard=ratio(n11,n01+n10+n11),
        unavailable_population_flags=int(a[unavailable].sum()),
        unavailable_population_flag_rate=ratio(int(a[unavailable].sum()),int(unavailable.sum())))

def evaluate_held_out(rows, split, artifacts):
    """Pure evaluation for exactly the saved held-out participants; no fits or writes."""
    if set(rows.participant_id) != set(split.held_out_ids) or set(rows.participant_id)&set(split.development_ids):
        raise ValueError('Exactly the held-out participant membership is required.')
    if (len(rows),rows.participant_id.nunique()) != (268,7):
        raise ValueError('Unexpected frozen held-out dimensions.')
    if rows.duplicated(KEYS).any() or rows[KEYS].isna().any().any():
        raise ValueError('Invalid held-out keys.')
    rows = rows.sort_values(KEYS).reset_index(drop=True)
    data = prepare_feature_data(rows,'A')
    if not data.metadata.equals(rows[KEYS]) or list(data.X.columns)!=FEATURES:
        raise ValueError('Misaligned or reordered feature data.')
    X = data.X
    meta = data.metadata
    k = 4
    metrics, labels, silhouettes = internal_metrics(artifacts.clustering,X)
    rep,_ = participant_representation(meta,labels,k)
    profiles = _profiles(X,meta,labels,k)
    names = {p['cluster']:p['label'] for p in artifacts.metadata['clustering']['profiles']}
    for frame in (rep,profiles):
        frame.insert(1,'label',frame.cluster.map(names))
    transitions, probabilities, transition_info = transition_counts(meta,labels,k)
    population = score_observations(artifacts.anomaly,X)
    if not population.index.equals(X.index) or not np.isfinite(population[['anomaly_score','decision_function']].to_numpy()).all():
        raise ValueError('Invalid population scores.')
    daily = meta.copy().assign(cluster=labels, population_flag=population.is_anomaly.to_numpy(),
                               anomaly_score=population.anomaly_score.to_numpy())
    rate = dict(days=len(daily),participants=daily.participant_id.nunique(),
                flags=int(daily.population_flag.sum()),flag_rate=daily.population_flag.mean(),
                equal_person_flag_rate=daily.groupby('participant_id').population_flag.mean().mean())
    by_cluster=[]
    for c in range(k):
        g=daily[daily.cluster==c]
        n=int(g.population_flag.sum())
        by_cluster.append(dict(cluster=c,label=names[c],days=len(g),flags=n,flag_rate=ratio(n,len(g)),
                               mean_score=g.anomaly_score.mean()))
    distribution = population.anomaly_score.describe(percentiles=[.1,.25,.5,.75,.9]).to_dict()
    scores = score_personal_history(rows,artifacts.baseline_config)
    audited = audit_history(rows,scores,artifacts.baseline_config)
    if audited!=len(rows):
        raise ValueError('Incomplete chronological audit.')
    personal = summarize_personal_days(scores)
    paired = daily.merge(personal,on=KEYS,validate='one_to_one',how='inner')
    if len(paired)!=len(rows):
        raise ValueError('Participant-day mismatch.')
    personal_summary=day_metrics(personal)
    if personal_summary['decided']+personal_summary['insufficient']+personal_summary['indeterminate']!=len(rows):
        raise ValueError('Outcome accounting mismatch.')
    matrix,comparison=compare_flags(paired)
    if comparison['paired_days']!=personal_summary['decided']:
        raise ValueError('Paired denominator mismatch.')
    states=[]
    for status in STATUS:
        g=paired[paired.status==status]
        states.append(dict(status=status,days=len(g),population_flags=int(g.population_flag.sum()),
                           population_flag_rate=ratio(int(g.population_flag.sum()),len(g))))
    # Counts and distributions only; no participant-day keys leave this function.
    tables=dict(clustering_summary=pd.DataFrame([metrics]), cluster_representation=rep,cluster_profiles=profiles,
        silhouette_distribution=pd.DataFrame([silhouette_distribution(silhouettes)]),
        transition_counts=transitions.reset_index(),transition_probabilities=probabilities.reset_index(),
        transition_summary=pd.DataFrame([transition_info]),anomaly_summary=pd.DataFrame([rate]),
        anomaly_by_cluster=pd.DataFrame(by_cluster),anomaly_score_distribution=pd.DataFrame([distribution]),
        personal_summary=pd.DataFrame([personal_summary]),personal_feature_summary=feature_metrics(scores),
        personal_outcomes=pd.DataFrame(states),paired_flags=matrix.reset_index(),
        comparison_summary=pd.DataFrame([comparison]))
    # Fixed bins for anomaly score (scores reversed from IsolationForest); no tuning.
    hist,edges=np.histogram(daily.anomaly_score.to_numpy(),bins=np.linspace(0,1,21))
    if int(hist.sum())!=len(rows):
        raise ValueError('Unexpected anomaly score range.')
    tables['anomaly_histogram']=pd.DataFrame({'left':edges[:-1],'right':edges[1:],'days':hist})
    return tables

def verify_receipt(path, actual):
    """Match immutable migration evidence; tolerate only tiny numerical roundoff."""
    saved=json.loads(Path(path).read_text(encoding='utf-8'))
    numeric={'silhouette','inertia_per_row'}
    if saved.keys()!=actual.keys() or any(saved[k]!=actual[k] for k in actual if k not in numeric):
        raise ValueError('Migration receipt differs from reproduced compatibility checks.')
    for k in numeric:
        if not np.isclose(saved[k],actual[k],rtol=1e-8,atol=1e-10):
            raise ValueError('Migration metric mismatch: '+k)
    if saved.get('checks_passed') is not True or saved.get('held_out_scored') is not False:
        raise ValueError('Invalid migration receipt.')

def plot_tables(tables,out):
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(2,2,figsize=(11,8),constrained_layout=True)
    r=tables['cluster_representation']
    ax[0,0].bar(r.cluster,r.observations,color='#287D8E')
    ax[0,0].set(title='Held-out cluster occupancy',xlabel='Frozen cluster ID',ylabel='Days',xticks=range(4))
    h=tables['anomaly_histogram']
    ax[0,1].bar(h.left,h.days,width=h.right-h.left,align='edge',color='#287D8E')
    ax[0,1].axvline(.5785098123711094,color='#CE7026',label='Frozen threshold')
    ax[0,1].set(title='Population unusualness scores',xlabel='Anomaly score (not probability)',ylabel='Days')
    ax[0,1].legend()
    p=tables['personal_outcomes']
    ax[1,0].barh(['Not flagged','Flagged','Insufficient history','Indeterminate'],p.days,color='#287D8E')
    ax[1,0].invert_yaxis();ax[1,0].set(title='Personal baseline outcomes',xlabel='Days')
    m=tables['paired_flags'].iloc[:,1:].to_numpy(dtype=int)
    ax[1,1].imshow(m,cmap='Blues',vmin=0)
    for i in range(2):
        for j in range(2):
            ax[1,1].text(j,i,str(m[i,j]),ha='center',va='center',color='white' if m.max() and m[i,j]>m.max()*.65 else 'black')
    ax[1,1].set(title='Paired determinate days only',xlabel='Personal flag',ylabel='Population flag',
                 xticks=[0,1],yticks=[0,1],xticklabels=['No','Yes'],yticklabels=['No','Yes'])
    fig.savefig(Path(out)/'held_out_overview.png',dpi=180);plt.close(fig)

def make_summary(tables):
    c=tables['clustering_summary'].iloc[0]; a=tables['anomaly_summary'].iloc[0]
    p=tables['personal_summary'].iloc[0]; q=tables['comparison_summary'].iloc[0]
    def percent(v):return f'{100*v:.2f}%' if pd.notna(v) else 'undefined'
    def number(v):return f'{v:.4f}' if pd.notna(v) else 'undefined'
    return ('# Task 4.5 held-out evaluation\n'
            'Frozen configuration; no model fitting, threshold tuning or cluster relabeling.\n'
            f'268 eligible days, 7 participants. Occupied clusters: {int(c.occupied)}. Silhouette: {number(c.silhouette)}.\n'
            f'Population flags: {int(a["flags"])}/268 ({percent(a.flag_rate)}); equal-person rate {percent(a.equal_person_flag_rate)}.\n'
            f'Personal decisions: {int(p.decided)}/268; flags {int(p.flagged)}/{int(p.decided)} ({percent(p.flag_rate)}); '
            f'insufficient {int(p.insufficient)}, indeterminate {int(p.indeterminate)}.\n'
            f'Paired days: {int(q.paired_days)}; agreement {percent(q.agreement)}, flag Jaccard {number(q.flag_jaccard)}.\n'
            'No verified clinical or anomaly truth labels; no accuracy or false-positive estimates.\n')

def run(dataset_path,split_path,reports_dir,models_dir,src_dir):
    """Explicit local final evaluation. Publish aggregate files once; failed attempt is retained."""
    from src.preprocessing import load_processed_dataset,load_participant_split,split_dataset
    reports=Path(reports_dir);folder=reports/'final_evaluation';out=folder/'held_out'
    marker=folder/'held_out_attempt.json'
    if out.exists() or marker.exists():
        raise ValueError('Held-out attempt already recorded. Review existing results or failure; do not rerun.')
    freeze=folder/'evaluation_freeze.json'; receipt=folder/'runtime_compatibility.json'
    args=(dataset_path,split_path,reports_dir,models_dir,src_dir)
    if not receipt.is_file():
        raise ValueError('Run the approved runtime compatibility check first.')
    artifacts, actual=check_development(freeze,*args)
    verify_receipt(receipt,actual)
    receipt_hash=sha(receipt)
    df=load_processed_dataset(dataset_path)
    split=load_participant_split(df,dataset_path,split_path)
    dev,held=split_dataset(df,split)
    if (len(dev),dev.participant_id.nunique(),len(held),held.participant_id.nunique())!=(782,25,268,7):
        raise ValueError('Frozen partition dimensions mismatch.')
    del df,dev
    check_migration(freeze,*args)
    # Exclusive marker: only one authorized attempt; no deletion after failure.
    with marker.open('x',encoding='utf-8') as f:
        json.dump(dict(task='4.5',freeze_sha256=FREEZE_SHA,runtime_receipt_sha256=receipt_hash,
                       evaluation_source_sha256=sha(__file__),started_utc=datetime.now(timezone.utc).isoformat()),f,indent=2)
    try:
        tables=evaluate_held_out(held,split,artifacts)
        with tempfile.TemporaryDirectory(dir=folder,prefix='.held-out-') as tmp:
            stage=Path(tmp)/'result';stage.mkdir()
            for name,frame in tables.items():
                frame.to_csv(stage/(name+'.csv'),index=False)
            plot_tables(tables,stage)
            (stage/'held_out_summary.md').write_text(make_summary(tables),encoding='utf-8')
            check_migration(freeze,*args)
            if sha(receipt)!=receipt_hash:
                raise ValueError('Compatibility receipt changed during evaluation.')
            output_hashes={p.name:sha(p) for p in stage.iterdir()}
            record=dict(task='4.5',freeze_sha256=FREEZE_SHA,runtime_receipt_sha256=receipt_hash,
                        evaluation_source_sha256=sha(__file__),attempt_sha256=sha(marker),
                        held_out_scored=True,held_out_rows=268,held_out_participants=7,
                        model_fitted=False,history_audited_days=268,output_sha256=output_hashes)
            (stage/'evaluation_verification.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
            stage.rename(out)
    except Exception as e:
        (folder/'held_out_failure.txt').write_text(f'{type(e).__name__}: {e}\nReview before retry.\n',encoding='utf-8')
        raise
    print(make_summary(tables))
    print('Saved aggregate outputs:',out)
    return out

def main():
    from src.config import PROCESSED_DATA_FILE,PARTICIPANT_SPLIT_FILE,REPORTS_DIR,MODELS_DIR
    run(PROCESSED_DATA_FILE,PARTICIPANT_SPLIT_FILE,REPORTS_DIR,MODELS_DIR,Path(__file__).resolve().parent)

if __name__=='__main__':
    main()
