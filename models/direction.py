from __future__ import annotations
from pathlib import Path
import joblib
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier

DEFAULT_FEATURES=["obi_1","obi_5","obi_10","micro_minus_mid_bps","trade_imbalance_1s","ret_0.5s_bps","ret_1s_bps","ret_2s_bps","ret_5s_bps","spread_bps","realized_vol_1s","book_obi_delta_1"]

class DirectionModel:
    def __init__(self, kind="logistic", model=None, features=None):
        self.kind=kind; self.features=features or DEFAULT_FEATURES; self.model=model or self._new(kind)
    def _new(self,k):
        if k=="rf": return RandomForestClassifier(n_estimators=300,max_depth=6,min_samples_leaf=20,n_jobs=-1,class_weight="balanced_subsample",random_state=7)
        return LogisticRegression(C=0.2,max_iter=2000,class_weight="balanced",random_state=7)
    def fit(self,df,label_col="label"):
        X=df[self.features].replace([np.inf,-np.inf],np.nan).fillna(0).values; y=df[label_col].values
        self.model.fit(X,y); return self
    def predict_proba(self,row:dict)->float:
        X=np.array([[float(row.get(f,0.0) or 0.0) for f in self.features]])
        p=self.model.predict_proba(X)[0]
        return float(p[1]) if len(p)>1 else float(p[0])
    def save(self,path): joblib.dump(self,path)
    @classmethod
    def load(cls,path): return joblib.load(path)
