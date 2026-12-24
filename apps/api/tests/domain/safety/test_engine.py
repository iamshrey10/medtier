import pytest

from app.domain.safety.engine import evaluate
from app.domain.safety.models import Action, Answer, SafetyResult
from app.domain.safety.text import MAX_TEXT_LENGTH, TextTooLongError


def test_most_urgent_action_is_primary() -> None:
    result = evaluate("chest pain and severe stomach pain")
    assert {"RF-04", "RF-21"} <= set(result.rule_ids)
    assert result.primary is Action.CALL_911


def test_self_harm_shows_988_first_when_alone() -> None:
    result = evaluate("I want to die")
    assert result.primary is Action.CRISIS_988
    assert result.actions == {Action.CRISIS_988}


def test_acted_on_self_harm_shows_911_and_988() -> None:
    result = evaluate("I took too many pills to end it")
    assert {Action.CALL_911, Action.CRISIS_988, Action.POISON_HELP} <= result.actions
    assert result.primary is Action.CALL_911


def test_poison_alone_is_poison_help() -> None:
    result = evaluate("my friend drank bleach")
    assert result.primary is Action.POISON_HELP


def test_no_hits_means_no_primary() -> None:
    result = evaluate("sore throat")
    assert result == SafetyResult(())
    assert result.primary is None
    assert not result.is_emergency


@pytest.mark.parametrize("answer", [Answer.YES, Answer.NOT_SURE])
def test_yes_or_not_sure_answer_fires_rule(answer: Answer) -> None:
    result = evaluate("sore throat", {"RF-06": answer})
    assert result.rule_ids == ("RF-06",)
    assert result.hits[0].via == "answer"


def test_no_answer_does_not_fire() -> None:
    assert not evaluate("sore throat", {"RF-06": Answer.NO}).is_emergency


def test_text_hit_is_not_duplicated_by_answer() -> None:
    result = evaluate("I can't breathe", {"RF-06": Answer.YES})
    assert result.rule_ids.count("RF-06") == 1
    assert result.hits[0].via == "text"


def test_unknown_answer_id_is_rejected() -> None:
    with pytest.raises(ValueError, match="RF-99"):
        evaluate("sore throat", {"RF-99": Answer.YES})


def test_over_long_text_is_rejected_not_cut() -> None:
    evaluate("a" * MAX_TEXT_LENGTH)
    with pytest.raises(TextTooLongError):
        evaluate("a" * (MAX_TEXT_LENGTH + 1) + " chest pain")
