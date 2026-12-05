# SMS Spam Classifier with Model Comparison and Error Analysis

Compares three machine learning models for detecting spam SMS, explains what
drives the predictions, and analyses where the model fails, including on Tamil
and Tanglish messages.

## What this project does
1. Trains Naive Bayes, Logistic Regression and Linear SVM on the same
   train/test split (80/20, stratified) and compares them in one table
2. Shows the top words that push a message towards spam or normal
3. Shows the precision/recall trade-off as the decision threshold changes
4. Saves the trained model with joblib
5. Lists misclassified messages for error analysis (errors.csv, findings.txt)
6. Tests the model on Tamil and Tanglish messages to show its limits

## Dataset
SMS Spam Collection (UCI):
https://archive.ics.uci.edu/dataset/228/sms+spam+collection

The dataset file is not included in this repository. Download it and save it
as spam.csv in the project folder.

## Tech used
Python, scikit-learn, pandas, numpy, joblib

## How to run
1. Install Python 3.9 or newer.
2. Install the libraries: python -m pip install pandas scikit-learn joblib
3. Put spam.csv in this folder.
4. Run: python spam_upgrade.py

## Results (held-out 20% test set)

| Model | Accuracy | Precision | Recall | F1 |
|---|---|---|---|---|
| Naive Bayes | 0.9623 | 1.0000 | 0.7023 | 0.8251 |
| Logistic Regression | 0.9787 | 0.9160 | 0.9160 | 0.9160 |
| Linear SVM | 0.9836 | 0.9524 | 0.9160 | 0.9339 |

The best model by F1 was Linear SVM (F1 = 0.9339).

Why not accuracy alone: only about 13% of messages are spam, so a model that
predicts "normal" for everything would still score about 87% accuracy.
Precision, recall and F1 show how well spam is actually detected.

## Key findings
- Words pushing a message towards spam: txt, call, text, reply, free, www, mobile, uk, to, chat
- Words pushing a message towards normal: my, me, ok, that, at, gt, lt, da, its, yup
- Raising the decision threshold gave fewer false alarms (higher precision) but
  missed more spam (lower recall)
- Full error analysis is in findings.txt

## Limitations
- Trained only on English SMS text, so it performs poorly on Tamil and Tanglish
- The dataset is old and small, so newer scam styles may be missed
- The model reads words only; it ignores links and phone-number patterns

## Future work
- Train on a larger dataset that includes Tamil and Tanglish messages
- Add features for links and phone numbers
- Build a small Streamlit app where users paste a message and get a prediction
