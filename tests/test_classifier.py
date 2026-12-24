from nyayagent.classifier import IssueClassifier, load_dataset, train


def test_dataset_has_at_least_25_per_category():
    texts, labels = load_dataset()
    from collections import Counter
    counts = Counter(labels)
    assert len(counts) == 10
    assert all(v >= 25 for v in counts.values())


def test_predict_returns_category_confidence_top3():
    clf = IssueClassifier(model=train())
    out = clf.predict("my employer has not paid my salary for 3 months")
    assert out["category"] == "labour"
    assert 0 < out["confidence"] <= 1
    assert len(out["top3"]) == 3
    assert out["top3"][0]["category"] == out["category"]


def test_predict_hinglish():
    clf = IssueClassifier(model=train())
    out = clf.predict("factory owner ne meri tankhwah rok li hai")
    assert out["category"] == "labour"


def test_predict_rejects_empty():
    clf = IssueClassifier(model=train())
    try:
        clf.predict("   ")
        assert False, "expected ValueError"
    except ValueError:
        pass


def test_predict_rejects_non_string():
    clf = IssueClassifier(model=train())
    for bad in (None, 42, ["salary not paid"]):
        try:
            clf.predict(bad)
            assert False, "expected ValueError"
        except ValueError:
            pass
