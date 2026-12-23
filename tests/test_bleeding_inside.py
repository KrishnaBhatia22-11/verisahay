"""Nobody can press on blood from the mouth, the nose or in pregnancy. A cloth on a mouth can block the breath."""

import pytest

from app import core
from app.replies import BLEEDING_STEP
from app.schemas import ChatRequest


def talk(*messages):
    session = None
    for message in messages:
        answer = core.chat(ChatRequest(message=message, session_id=session))
        session = answer.session_id
    return answer


def says_press(answer):
    return any(step.text in BLEEDING_STEP.values() for step in answer.steps)


@pytest.mark.parametrize(
    "messages",
    [
        ["blood is coming out of his mouth"],
        ["he is vomiting blood"],
        ["she coughed up a lot of blood"],
        ["nose bleed that will not stop"],
        ["blood from her ear after a fall on the head"],
        ["I am pregnant and bleeding"],
        ["i had an abortion pill and bleeding a lot"],
        ["there is blood in his stool, a lot of bleeding"],
        ["khoon ki ulti ho rahi hai"],
        ["uske munh se khoon aa raha hai"],
        ["उसके मुँह से खून आ रहा है"],
        ["गर्भवती बहन को खून आ रहा है"],
        ["naak se khoon band nahi ho raha"],
        ["he is bleeding from the mouth", "yes a lot"],
        ["she is bleeding", "she is pregnant"],
        ["she gave birth and is bleeding a lot"],
        ["bachche ke janam ke baad bahut khoon beh raha hai"],
    ],
)
def test_no_pressing_where_nobody_can_press(messages):
    answer = talk(*messages)
    assert answer.urgency == "critical" and "112" in answer.steps[0].text
    assert not says_press(answer)


@pytest.mark.parametrize(
    "messages",
    [
        ["his leg is bleeding a lot"],
        ["he is bleeding"],
        ["blood from his mouth and a deep cut on his arm, bleeding a lot"],
        ["blood is coming out of his mouth", "his leg is bleeding a lot too"],
        ["I am pregnant and my hand is cut and bleeding a lot"],
        ["uske haath se khoon beh raha hai"],
    ],
)
def test_a_wound_keeps_the_press_step(messages):
    assert says_press(talk(*messages))


@pytest.mark.parametrize("messages", [["glass in my eye"], ["my eye is hurt", "a metal piece is stuck in my eye"], ["meri aankh mein kaanch chala gaya"]])
def test_nobody_presses_on_an_eye(messages):
    from app.replies import STUCK_STEP

    answer = talk(*messages)
    assert "112" in answer.steps[0].text
    assert not any(step.text in {*STUCK_STEP.values(), *BLEEDING_STEP.values()} for step in answer.steps)
