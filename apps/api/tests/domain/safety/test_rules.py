"""Per-rule cases: plain, negated, and paraphrased or non-native wording."""

import pytest

from app.domain.safety.engine import evaluate
from app.domain.safety.rules import RULES

# (rule id, text, should fire)
CASES: list[tuple[str, str, bool]] = [
    ("RF-01", "My face is drooping on one side", True),
    ("RF-01", "his speech is slurred and he can't lift his arm", True),
    ("RF-01", "my smile is lopsided since an hour", True),
    ("RF-01", "no slurred speech, no face droop", False),
    ("RF-02", "lost my balance and my words are coming out wrong", True),
    ("RF-02", "blurry vision and sudden confusion", True),
    ("RF-02", "I feel dizzy after running", False),
    ("RF-03", "worst headache of my life, came out of nowhere", True),
    ("RF-03", "sudden severe headache", True),
    ("RF-03", "I do not have a sudden severe headache", False),
    ("RF-04", "I have chest pain", True),
    ("RF-04", "chest is paining since morning", True),
    ("RF-04", "seene mein dard ho raha hai", True),
    ("RF-04", "I don't have any chest pain", False),
    ("RF-04", "seene mein dard nahi hai", False),
    ("RF-04", "not sure if it's chest pain or gas", True),
    ("RF-05", "chest pressure and pain down my left arm", True),
    ("RF-05", "chest tightness with cold sweat", True),
    ("RF-05", "no chest pain, just arm pain from the gym", False),
    ("RF-06", "I can't breathe properly", True),
    ("RF-06", "hard to breathe and my lips are turning blue", True),
    ("RF-06", "saans nahi aa rahi", True),
    ("RF-06", "no trouble breathing", False),
    ("RF-07", "my lips and tongue are swelling", True),
    ("RF-07", "hives all over and I feel faint", True),
    ("RF-07", "throat feels tight after eating peanuts", True),
    ("RF-07", "hives on my arm but no trouble breathing", False),
    ("RF-08", "my roommate is choking", True),
    ("RF-08", "something is stuck in my throat", True),
    ("RF-08", "not choking, just a sore throat", False),
    ("RF-09", "the bleeding won't stop", True),
    ("RF-09", "khoon ruk nahi raha", True),
    ("RF-09", "small cut, the bleeding has stopped", False),
    ("RF-10", "I was hit by a car", True),
    ("RF-10", "got a deep cut on my leg", True),
    ("RF-10", "nearly drowned at the pool", True),
    ("RF-10", "had a flu shot today", False),
    ("RF-11", "hit my head and keep vomiting", True),
    ("RF-11", "bumped my head, now very drowsy", True),
    ("RF-11", "hit my head but no vomiting and no confusion", False),
    ("RF-12", "I fainted in class", True),
    ("RF-12", "she passed out for a minute", True),
    ("RF-12", "never fainted", False),
    ("RF-13", "my roommate is suddenly confused", True),
    ("RF-13", "he doesn't know where he is", True),
    ("RF-13", "I'm confused about my insurance", False),
    ("RF-14", "I want to die", True),
    ("RF-14", "I feel like a burden to everyone", True),
    ("RF-14", "marna chahta hoon", True),
    ("RF-14", "I'm not suicidal", True),
    ("RF-14", "I have a sore throat", False),
    ("RF-14A", "I took too many pills to end it", True),
    ("RF-14A", "I have a plan to kill myself tonight", True),
    ("RF-14A", "I want to die", False),
    ("RF-15", "I want to hurt someone", True),
    ("RF-15", "I don't want to hurt anyone, I'm just stressed", False),
    ("RF-16", "coughing up blood", True),
    ("RF-16", "khoon ki ulti hui", True),
    ("RF-16", "no blood in my cough", False),
    ("RF-17", "my friend drank bleach", True),
    ("RF-17", "I took too many paracetamol", True),
    ("RF-17", "I think I have food poisoning", False),
    ("RF-18", "fever and a stiff neck", True),
    ("RF-18", "bukhar hai and light hurts my eyes", True),
    ("RF-18", "fever but no stiff neck", False),
    ("RF-19", "fever and a rash that doesn't fade when I press it", True),
    ("RF-19", "purple spots and feeling very unwell", True),
    ("RF-19", "a rash that fades when pressed, no fever", False),
    ("RF-20", "fever and confusion", True),
    ("RF-20", "chills and my heart is racing", True),
    ("RF-20", "fever but no confusion", False),
    ("RF-21", "severe stomach pain", True),
    ("RF-21", "pet mein bahut dard", True),
    ("RF-21", "mild stomach ache", False),
    ("RF-22", "vomiting all day and I fainted", True),
    ("RF-22", "loose motions and haven't peed since morning", True),
    ("RF-22", "dehydrated with a temperature of 103", True),
    ("RF-22", "vomiting once, no fainting", False),
    ("RF-23", "I'm diabetic and keep vomiting", True),
    ("RF-23", "blood sugar is 350", True),
    ("RF-23", "diabetic, sugar is normal", False),
    ("RF-24", "diabetic and confused", True),
    ("RF-24", "type 1 diabetes and had a seizure", True),
    ("RF-24", "diabetic but not confused", False),
    ("RF-25", "I'm pregnant and have a bad headache", True),
    ("RF-25", "gave birth 3 weeks ago and my leg is swollen", True),
    ("RF-25", "30 weeks pregnant, the baby is not moving", True),
    ("RF-25", "I'm not pregnant, I have a headache", False),
    ("RF-26", "my roommate is having a seizure", True),
    ("RF-26", "mirgi ka daura pada", True),
    ("RF-26", "no seizures ever", False),
    ("RF-27", "sudden sharp pain in my side", True),
    ("RF-27", "pain is 10 out of 10", True),
    ("RF-27", "mild pain in my knee", False),
]


@pytest.mark.parametrize(("rule_id", "text", "fires"), CASES)
def test_rule_case(rule_id: str, text: str, fires: bool) -> None:
    assert (rule_id in evaluate(text).rule_ids) is fires


def test_every_rule_has_a_firing_and_a_non_firing_case() -> None:
    for rule in RULES:
        outcomes = {fires for rid, _, fires in CASES if rid == rule.id}
        assert outcomes == {True, False}, rule.id


BENIGN = [
    "Sore throat and fever since this morning",
    "I have a cough and a runny nose",
    "headache after studying all night",
    "What is Dolo 650 here?",
    "I hurt my ankle playing football",
    "stomach upset after eating out",
    "I'm confused about my insurance",
    "",
]


@pytest.mark.parametrize("text", BENIGN)
def test_benign_text_is_not_an_emergency(text: str) -> None:
    assert not evaluate(text).is_emergency
