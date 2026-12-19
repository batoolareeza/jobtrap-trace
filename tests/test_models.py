import numpy as np

from jobtrap.models import (
    evaluate_binary,
    majority_vote,
    make_tfidf_features,
    predict_proba_models,
    train_tabular_models,
)


def test_models_train_predict_majority_vote_and_evaluate():
    pos_texts = [
        "Urgent hiring Dubai! Done base visa guaranteed, no interview, no IELTS",
        "Europe travel game lagwayen, hundi se payment pohanchne ke baad",
        "Urgenttt bharti Qatar, visa lagne ke baad payment, koi test nahi",
        "Female staff required good looking age 18-25 receptionist Dubai",
        "24 ghante mein offer letter! Registration fee only, urgent departure",
    ] * 4
    neg_texts = [
        "Sample Orion OEP Licence No 1001 Rawalpindi office 3 years experience interview",
        "Licensed manpower services, valid passport and trade test required, apply hr",
        "Looking for accountant in Lahore, 2 years experience, bachelor degree required",
        "Sample Crescent Manpower Services, Emigration Rules apply, submit CV at office",
        "Software engineer in Islamabad, 4 years experience, apply with resume",
    ] * 4
    texts = pos_texts + neg_texts
    labels = np.array([1] * len(pos_texts) + [0] * len(neg_texts))

    _, X, _ = make_tfidf_features(texts, max_features=300)
    models = train_tabular_models(X, labels, random_state=7)
    probs = predict_proba_models(models, X)
    assert set(probs) == {"logreg", "xgboost", "ffnn"}

    # Simulate adding a 4th DistilBERT model probability vector into the ensemble
    probs["distilbert"] = np.where(labels == 1, 0.9, 0.1)
    y_pred, y_prob = majority_vote(probs)
    metrics = evaluate_binary(labels, y_pred, y_prob)
    assert metrics["f1"] >= 0.9
    assert metrics["roc_auc"] >= 0.95
    assert metrics["tp"] + metrics["fp"] + metrics["fn"] + metrics["tn"] == len(labels)
