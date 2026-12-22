"""Can acquisition metadata alone predict the UNIFESP label? (Data section of the paper)
Random forest on photometric interpretation, bits stored, rows, cols; patient-grouped 5-fold CV; single-label training images.
Run: python metadata_shortcut_test.py <train.csv from the UNIFESP Kaggle release>
"""
import sys, pathlib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GroupKFold, cross_val_predict
from sklearn.metrics import accuracy_score, f1_score

tags = pd.read_csv(pathlib.Path(__file__).parent / "results/eda/dicom_tags.csv")
lab = pd.read_csv(sys.argv[1])
lab["label"] = lab["Target"].astype(str).str.split()
lab = lab[lab.label.str.len() == 1].assign(label=lambda d: d.label.str[0])
d = tags[tags.split == "train"].merge(lab[["SOPInstanceUID", "label"]], left_on="uid", right_on="SOPInstanceUID")
X = d[["bits_stored", "rows", "cols"]].assign(mono1=(d.photometric == "MONOCHROME1").astype(int))
y = d.label
for seed in (0, 1, 42):
    p = cross_val_predict(RandomForestClassifier(n_estimators=200, random_state=seed), X, y, cv=GroupKFold(5), groups=d.patient_id)
    print(f"seed {seed}: n={len(d)} accuracy={accuracy_score(y, p):.3f} macro-F1={f1_score(y, p, average='macro'):.3f} majority={y.value_counts(normalize=True).iloc[0]:.3f}")
