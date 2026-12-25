"""Hand-written examples only. No real complaint text belongs in this repository."""
import pandas as pd
import pytest

from complaintiq.config import LABELS
from complaintiq.text import evaluate, prepare, rules


def test_every_mapped_label_is_one_of_ours():
    m = pd.read_csv(prepare.LABEL_MAP)
    used = m[m.status != "exclude"]
    assert set(used.label) <= set(LABELS)
    assert not used.duplicated(["issue", "sub_issue"]).any()
    assert m[m.status != "use"].reason.notna().all()      # every doubt or exclusion is explained


def test_categories_that_failed_the_reading_rule_are_left_out():
    df = pd.DataFrame({"issue": ["Managing an account"] * 2, "sub_issue": ["Banking errors", "Deposits and withdrawals"]})
    assert list(prepare.add_labels(df).label) == ["Errors or instructions missed"]
    assert not pd.read_csv(prepare.LABEL_MAP).status.eq("check").any()      # nothing left undecided


def test_cleaning_hides_amounts_redactions_and_the_company():
    out = prepare.clean_text("On XX/XX/XXXX Acme Bank took {$35.00} from my bank account!", "ACME BANK, N.A.")
    assert out.split() == ["on", "took", "moneyamount", "from", "my", "bank", "account"]


def test_two_word_names_and_payment_brands_are_hidden_too():
    out = prepare.clean_text("Harbor Federal charged me and Venmo kept my money", "HARBOR FEDERAL CREDIT UNION")
    assert out.split() == ["charged", "me", "and", "kept", "my", "money"]


def test_copied_text_is_dropped_and_the_first_is_kept():
    template = "i am writing to complain that the company failed to protect me from fraud on its service"
    df = pd.DataFrame({
        "received": ["2024-09-02", "2024-09-01", "2025-01-05"],
        "clean": [template + " yesterday", template, "my refund never arrived and nobody at the branch could tell me why it was late"]})
    kept = prepare.drop_copies(df)
    assert list(kept.received) == ["2024-09-01", "2025-01-05"]


def test_split_is_by_date_with_no_overlap():
    df = pd.DataFrame({"received": ["2024-08-01", "2024-11-30", "2024-12-01", "2024-12-31", "2025-01-01"]})
    assert [len(part) for part in prepare.split_by_date(df)] == [2, 2, 1]


def test_rules_on_the_example_from_the_brief():
    text = prepare.clean_text("My card payment was deducted twice, but the merchant only received one payment.")
    assert rules.predict([text, "hello there"], fallback="Delays") == ["Disputed transactions", "Delays"]


def test_macro_f1_by_hand():
    # A: precision 3/4, recall 3/3, F1 6/7. B: precision 1/1, recall 1/2, F1 2/3.
    actual, predicted = list("AAABB"), list("AAAAB")
    assert evaluate.macro_f1(actual, predicted) == pytest.approx((6 / 7 + 2 / 3) / 2)


def test_ignoring_a_rare_label_looks_fine_on_accuracy_only():
    actual, lazy = ["Big"] * 95 + ["Rare"] * 5, ["Big"] * 100
    assert sum(a == b for a, b in zip(actual, lazy)) / 100 == 0.95
    assert evaluate.macro_f1(actual, lazy) < 0.5


def test_cutoff_keeps_the_confident_and_sends_the_rest_to_a_person():
    actual, predicted = list("AAAAA"), list("AAABB")
    cut, accuracy, share = evaluate.confidence_cutoff(actual, predicted, [0.9, 0.8, 0.7, 0.6, 0.5], target=0.9)
    assert (cut, accuracy, share) == (0.7, 1.0, 0.6)
    assert evaluate.confidence_cutoff(actual, list("BBBBB"), [0.9] * 5) is None
