"""Intent classifier: word + character TF-IDF -> Logistic Regression."""
import csv, pathlib, joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.metrics import classification_report
from sklearn.pipeline import make_pipeline, make_union

ROOT = pathlib.Path(__file__).resolve().parent.parent
MODEL = ROOT / "data" / "intent_model.joblib"

def train(report=False):
    rows = list(csv.DictReader(open(ROOT / "data" / "intents.csv", encoding="utf-8")))
    X, y = [r["text"] for r in rows], [r["intent"] for r in rows]
    model = make_pipeline(
        make_union(TfidfVectorizer(ngram_range=(1, 2)),
                   TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5))),
        LogisticRegression(C=10, max_iter=2000))
    if report:
        cv = StratifiedKFold(4, shuffle=True, random_state=1)
        print(classification_report(y, cross_val_predict(model, X, y, cv=cv)))
    model.fit(X, y)
    joblib.dump(model, MODEL)
    return model

_model = None
def predict(text):
    global _model
    _model = _model or (joblib.load(MODEL) if MODEL.exists() else train())
    p = _model.predict_proba([text.lower()])[0]
    i = p.argmax()
    return _model.classes_[i], float(p[i])

if __name__ == "__main__":
    train(report=True)
