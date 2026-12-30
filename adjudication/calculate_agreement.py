#!/usr/bin/env python3
"""Compute pre-adjudication inter-rater agreement from two completed CSVs.

Usage:
  python adjudication/calculate_agreement.py reviewer1_sample.csv reviewer2_sample.csv reviewer1_flask.csv reviewer2_flask.csv

The script does not infer missing labels and refuses mismatched unit sets.
Cohen's kappa is computed on nominal categories, including 'uncertain' only
when both reviewers explicitly use it as a category.
"""
from __future__ import annotations
import csv, json, sys
from collections import Counter

def read_csv(path, key, label):
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows=list(csv.DictReader(f))
    out={}
    for row in rows:
        unit=row.get(key,"").strip()
        value=row.get(label,"").strip()
        if not unit: raise ValueError(f"{path}: blank unit identifier")
        if unit in out: raise ValueError(f"{path}: duplicate unit {unit}")
        if value: out[unit]=value
    return out

def metrics(a,b):
    if set(a)!=set(b):
        missing_a=sorted(set(b)-set(a)); missing_b=sorted(set(a)-set(b))
        raise ValueError(f"Completed-unit mismatch; reviewer1 missing={missing_a}; reviewer2 missing={missing_b}")
    n=len(a)
    if not n: return {"n":0,"agreement":None,"kappa":None,"confusion":{}}
    labels=sorted(set(a.values())|set(b.values()))
    confusion={x:{y:0 for y in labels} for x in labels}
    for unit in a: confusion[a[unit]][b[unit]]+=1
    observed=sum(confusion[x][x] for x in labels)/n
    ca=Counter(a.values()); cb=Counter(b.values())
    expected=sum(ca[x]*cb[x] for x in labels)/(n*n)
    kappa=(observed-expected)/(1-expected) if expected!=1 else None
    return {"n":n,"agreement":observed,"kappa":kappa,"confusion":confusion,"labels":labels}

def main():
    if len(sys.argv)!=5:
        raise SystemExit(__doc__)
    s1=read_csv(sys.argv[1],"unit_id","reviewer_label")
    s2=read_csv(sys.argv[2],"unit_id","reviewer_label")
    f1=read_csv(sys.argv[3],"finding_id","rule_match_label")
    f2=read_csv(sys.argv[4],"finding_id","rule_match_label")
    report={"sample_rule_labels":metrics(s1,s2),"flask_rule_match_labels":metrics(f1,f2),
            "interpretation":"Pre-adjudication agreement only. Do not treat kappa as validity, accuracy, or evidence of independent ground truth. Report category prevalence and raw confusion matrices alongside kappa."}
    print(json.dumps(report,indent=2))
if __name__=="__main__": main()
