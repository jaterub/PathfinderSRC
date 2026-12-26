import copy
import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from motor.profile import (
    CandidateProfile,
    JobPreferences,
    Profile,
    SalaryPreferences,
    ScoringConfig,
    import_dashboard_profile,
    load_profile,
)

CLIENTES = Path(__file__).resolve().parents[1] / "clientes"
DEMO_02 = json.loads((CLIENTES / "demo-02/perfil.json").read_text(encoding="utf-8"))
DELETE = object()


def changed(path, value):
    """demo-02 con un único cambio, para que cada caso falle solo por ese motivo."""
    data = copy.deepcopy(DEMO_02)
    target = data
    *parents, last = path.split(".")
    for name in parents:
        target = target[int(name) if isinstance(target, list) else name]
    if value is DELETE:
        del target[last]
    else:
        target[last] = value
    return json.dumps(data)


# --- Perfiles publicados ---


@pytest.mark.parametrize("path", sorted(CLIENTES.glob("demo-*/perfil.json")), ids=lambda p: p.parent.name)
def test_published_profiles_round_trip(path):
    profile = load_profile(path)
    assert Profile.model_validate_json(profile.model_dump_json()) == profile


CLIENT_ANSWERS = ("skills.target", "skills.base", "skills.avoid")


def test_three_answers_are_enough_to_score():
    """Lo que el cliente no contesta es válido y no impide puntuar."""
    data = copy.deepcopy(DEMO_02)
    data["candidate"] = {}
    data["preferences"] = {}
    data["scoring"]["history"]["full_weight_since"] = None
    profile = Profile.model_validate_json(json.dumps(data))

    assert profile.missing_to_score("manual") == []
    assert profile.missing_to_score("email") == []
    assert {
        "candidate.years_experience",
        "preferences.objective",
        "preferences.target_roles",
        "preferences.excluded_roles",
        "preferences.salary.minimum",
        "preferences.salary.target",
        "preferences.max_required_years",
        "preferences.work_modes",
        "preferences.locations",
        "preferences.excluded_locations",
        "scoring.history.full_weight_since",
    } <= set(profile.unknown_fields())


@pytest.mark.parametrize("path", [
    "preferences.max_required_years", "preferences.salary.target",
    "preferences.salary.minimum", "preferences.target_roles",
])
def test_each_optional_answer_can_be_unknown(path):
    profile = Profile.model_validate_json(changed(path, None))
    assert path in profile.unknown_fields()
    assert profile.missing_to_score("manual") == []


@pytest.mark.parametrize("path", CLIENT_ANSWERS)
def test_client_can_choose_a_skill_that_is_neutral_in_the_sector(path):
    skill = DEMO_02["skills"]["neutral"][0]
    chosen = DEMO_02["skills"][path.split(".")[1]] + [skill]
    profile = Profile.model_validate_json(changed(path, chosen))
    assert skill in profile.skills.neutral


def test_client_answers_without_sector_values_are_valid():
    data = {key: DEMO_02[key] for key in ("schema_version", "candidate", "preferences")}
    data["skills"] = {path.split(".")[1]: DEMO_02["skills"][path.split(".")[1]]
                      for path in CLIENT_ANSWERS}
    missing = Profile.model_validate_json(json.dumps(data)).missing_to_score("manual")
    assert missing
    assert all(path.startswith("scoring.") for path in missing)


def test_demo_01_facts_come_from_its_cv():
    profile = load_profile(CLIENTES / "demo-01/perfil.json")
    cv = (CLIENTES / "demo-01" / "cv.md").read_text(encoding="utf-8")
    for fact in profile.candidate.skills + profile.candidate.previous_roles:
        assert fact in cv


@pytest.mark.parametrize("client", ["demo-01", "demo-02"])
def test_demo_clients_can_score_pasted_offers(client):
    assert load_profile(CLIENTES / client / "perfil.json").missing_to_score("manual") == []


def test_unconfigured_source_cannot_score():
    profile = load_profile(CLIENTES / "demo-02/perfil.json")
    assert profile.missing_to_score("email") == []
    assert "scoring.sources.api.lead_from" in profile.missing_to_score("api")


@pytest.mark.parametrize("path", [
    "skills.avoid", "scoring.skills", "scoring.experience", "roles.title_target",
    "scoring.excluded_score",
])
def test_missing_rule_is_reported_by_path(path):
    assert path in Profile.model_validate_json(changed(path, None)).missing_to_score("email")


def test_required_families_are_reported():
    data = json.loads(changed("roles.families", None))
    data["roles"]["partial"] = None
    profile = Profile.model_validate_json(json.dumps(data))
    assert "roles.families" in profile.missing_to_score("email")
    assert "roles.families" not in profile.missing_to_score("manual")


def test_empty_list_is_confirmed_and_null_is_unknown():
    confirmed = Profile.model_validate_json(changed("skills.avoid", []))
    assert "skills.avoid" not in confirmed.unknown_fields()
    assert confirmed.missing_to_score("manual") == []


# --- Versión y forma ---


@pytest.mark.parametrize("version", [DELETE, 0, 2, "1", True, None])
def test_invalid_schema_version(version):
    with pytest.raises(ValidationError):
        Profile.model_validate_json(changed("schema_version", version))


@pytest.mark.parametrize("path", [
    "extra", "candidate.extra", "preferences.extra", "roles.extra",
    "scoring.extra", "scoring.sources.linkedin",
])
def test_unknown_field(path):
    with pytest.raises(ValidationError):
        Profile.model_validate_json(changed(path, {}))


def test_yaml_is_not_accepted():
    with pytest.raises(ValidationError):
        Profile.model_validate_json("schema_version: 1\n")


# --- Incoherencias ---


@pytest.mark.parametrize(("path", "value", "message"), [
    ("skills.base", ["excel", "LEAN"], "more than one group"),
    ("skills.target", ["Previsión", "prevision"], "Repeated terms"),
    ("skills.target", ["sap*ewm"], "only allowed at the end"),
    ("skills.target", ["*"], "only allowed at the end"),
    ("preferences.excluded_roles", ["Supply  Chain Manager"], "excluded roles"),
    ("preferences.excluded_locations", ["zaragoza"], "excluded locations"),
    ("preferences.salary.minimum", 44001, "exceed target salary"),
    ("roles.partial.0.family", "nope", "Unknown family"),
    ("roles.families.1.id", "supply", "Repeated family id"),
    ("roles.families.0.match", {}, "at least one phrase"),
    ("roles.soft_excluded", None, "needs soft_excluded"),
    ("scoring.review_from", 68, "below lead"),
    ("scoring.excluded_score", 42, "below review"),
    ("scoring.experience.unknown_points", 33, "exceed their weight"),
    ("scoring.experience.points_by_years.8", 33, "exceed their weight"),
    ("scoring.title_related_points", 17, "exceed their weight"),
])
def test_incoherent_profile(path, value, message):
    with pytest.raises(ValidationError, match=message):
        Profile.model_validate_json(changed(path, value))


@pytest.mark.parametrize(("path", "value"), [
    ("scoring.skills.min_terms", 0),
    ("scoring.skills.base_factor", 1.1),
    ("scoring.history.earlier_weight", -0.1),
    ("scoring.history.full_weight_since", "ayer"),
    ("scoring.experience.points_by_years", {"-1": 5}),
    ("scoring.experience.points_by_years", {"dos": 5}),
    ("scoring.experience.points_by_years", {}),
    ("scoring.future_triggers", []),
    ("scoring.future_triggers", ["unknown"]),
    ("roles.families.0.match.sequences", [[["jefe"]]]),
    ("roles.families.0.match.sequences", [[["jefe"], []]]),
])
def test_out_of_range_values(path, value):
    with pytest.raises(ValidationError):
        Profile.model_validate_json(changed(path, value))


def test_years_are_read_as_numbers():
    profile = load_profile(CLIENTES / "demo-02/perfil.json")
    assert profile.scoring.experience.points_by_years[8] == 32


# --- Campos sueltos ---


@pytest.mark.parametrize("years", [None, 0, 4.5, 30])
def test_valid_experience(years):
    assert CandidateProfile(years_experience=years).years_experience == years


@pytest.mark.parametrize("years", [-1, "4", True, float("inf"), float("nan")])
def test_invalid_experience(years):
    with pytest.raises(ValidationError):
        CandidateProfile(years_experience=years)


@pytest.mark.parametrize("field", ["minimum", "target"])
@pytest.mark.parametrize("salary", [-1, "30000", True])
def test_invalid_salary(field, salary):
    with pytest.raises(ValidationError):
        SalaryPreferences(**{field: salary})


def test_invalid_modality():
    with pytest.raises(ValidationError):
        JobPreferences(work_modes=["unknown"])


@pytest.mark.parametrize("weights", [
    {"skills": 100},
    {"skills": 0, "experience": 100},
    {"skills": 40, "experience": 30, "similarity": 15, "role": 15},
])
def test_valid_weights(weights):
    assert ScoringConfig(weights=weights).weights == weights


@pytest.mark.parametrize("weights", [
    {},
    {"skills": 45, "experience": 20},
    {"skills": -10, "experience": 110},
    {"skills": 120},
    {"skills": "40", "experience": 60},
    {"skills": True, "experience": 99},
    {"skills": 40.0, "experience": 60},
    {"skills": None, "experience": 100},
    {"unknown": 100},
])
def test_invalid_weights(weights):
    with pytest.raises(ValidationError):
        ScoringConfig(weights=weights)


# --- Importador del perfil.json del dashboard ---


EXPORTED = {
    "objetivo": " Dirigir logística ",
    "salario_min": 44000,
    "anos_max": 11,
    "corte_lead": 68,
    "rumbo": ["Lean"],
    "base": ["Excel"],
    "resta": ["picking"],
    "neutro": [],
}


def test_import_dashboard_profile():
    profile = import_dashboard_profile(json.dumps(EXPORTED))

    assert profile.schema_version == 1
    assert profile.preferences.objective == "Dirigir logística"
    assert profile.preferences.salary.target == 44000
    assert profile.preferences.salary.minimum is None
    assert profile.preferences.max_required_years == 11
    assert profile.scoring.sources["api"].lead_from == 68
    assert profile.skills.target == ["Lean"]
    assert profile.skills.base == ["Excel"]
    assert profile.skills.avoid == ["picking"]
    assert "scoring.weights" in profile.missing_to_score("api")


def test_import_leaves_empty_values_unknown():
    empty = {key: [] if isinstance(value, list) else None for key, value in EXPORTED.items()}
    profile = import_dashboard_profile(json.dumps(empty | {"objetivo": ""}))
    assert profile == Profile(schema_version=1)


@pytest.mark.parametrize("change", [
    {"extra": 1}, {"salario_min": "44000"}, {"corte_lead": 101}, {"base": ["lean"]},
])
def test_import_rejects_invalid_profile(change):
    with pytest.raises(ValidationError):
        import_dashboard_profile(json.dumps(EXPORTED | change))


def test_import_rejects_incomplete_profile():
    with pytest.raises(ValidationError):
        import_dashboard_profile(json.dumps({"objetivo": "x"}))
