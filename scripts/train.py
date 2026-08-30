from __future__ import annotations
import argparse, pandas as pd
from pathlib import Path
from models.direction import DirectionModel
from sklearn.metrics import roc_auc_score

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('csv'); ap.add_argument('--label',default='label'); ap.add_argument('--model',default='logistic'); ap.add_argument('--out',default='models/direction.joblib'); args=ap.parse_args()
    df=pd.read_csv(args.csv); split=int(len(df)*0.7); val=int(len(df)*0.85)
    train=df.iloc[:split]; test=df.iloc[val:]
    m=DirectionModel(args.model).fit(train,args.label)
    p=[m.predict_proba(r) for r in test.to_dict('records')]
    auc=roc_auc_score(test[args.label],p) if len(set(test[args.label]))>1 else float('nan')
    print({'chronological_train':len(train),'untouched_test':len(test),'test_auc':auc})
    Path(args.out).parent.mkdir(parents=True,exist_ok=True); m.save(args.out)
if __name__=='__main__': main()
