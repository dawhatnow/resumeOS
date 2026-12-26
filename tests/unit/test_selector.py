from app.models import Bullet, Item, JobAnalysis, Profile
from app.planning.planner import ResumePlanner
from app.planning.selector import choose_bullets, is_repeat

LONG = "Built TradeView, a Fabric pipeline that loads monthly API data through bronze and gold layers, giving a ministry trade breakdowns for all 50 states."
SHORT = "Built TradeView, a Fabric pipeline that loads monthly data for all 50 states in layers."
OTHER = "Integrated AI agents into service workflows, automating manual staff steps."


def _bullets(*texts):
    return [Bullet(id=f"exp.1.{n}", text=t) for n, t in enumerate(texts, 1)]


def _choose(bullets, limit=4, scores=None):
    return [b.text for b in choose_bullets(bullets, limit, lambda b, _: (scores or {}).get(b.text, 0))]


def test_shorter_version_is_dropped_whichever_scores_higher():
    assert _choose(_bullets(LONG, SHORT, OTHER)) == [LONG, OTHER]
    assert _choose(_bullets(SHORT, LONG, OTHER), scores={SHORT: 5}) == [LONG, OTHER]


def test_dropped_repeat_frees_its_slot():
    assert _choose(_bullets(SHORT, LONG, OTHER), limit=2, scores={SHORT: 5, LONG: 4}) == [LONG, OTHER]


def test_bullet_that_combines_two_others_is_a_repeat():
    a = "Modeled call data as a SQL star schema so analysts could self-serve."
    b = "Automated quality scoring on a schedule, replacing manual spreadsheet reports."
    assert is_repeat("Modeled call data as a SQL star schema and automated quality scoring.", [a, b])


def test_new_number_or_different_work_is_not_a_repeat():
    assert not is_repeat("Built an API in Python serving 900 users.", ["Built an API in Python serving users."])
    assert not is_repeat("Built a parser in Python.", ["Built a scheduler in Python with Redis."])


def test_prefers_skills_not_shown_yet():
    item = Item(id="exp.1", title="Engineer", bullets=_bullets(
        "Wrote Python and SQL services for billing.",
        "Maintained Python and SQL jobs across teams.",
        "Deployed everything on Kubernetes clusters.",
    ))
    profile = Profile(experiences=[item])
    analysis = JobAnalysis(must_have=["Python", "SQL", "Kubernetes"], keywords=["Python", "SQL", "Kubernetes"])
    planner = ResumePlanner({"experiences": 1, "projects": 0, "bullets_per_item": 2})
    plan = planner.plan(analysis, profile)
    # On raw score the second Python + SQL bullet (6) beats Kubernetes (3).
    assert plan.selected[0].bullet_ids == ["exp.1.1", "exp.1.3"]
    assert plan.must_have_hit == 3
