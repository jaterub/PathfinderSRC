"""Contrato del perfil v1. Reglas, ausencias y versión: docs/perfil-v1.md."""
from collections.abc import Iterable, Iterator
from datetime import date
from itertools import combinations
from pathlib import Path
import re
from typing import Annotated, Any, Literal, Self
import unicodedata

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    model_validator,
)


def normalize(text: str) -> str:
    """Minúsculas, sin acentos y con espacios colapsados: así se comparan los términos."""
    decomposed = unicodedata.normalize("NFKD", text)
    plain = "".join(c for c in decomposed if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", plain.lower()).strip()


def _check_phrase(value: str) -> str:
    stem = value[:-1] if value.endswith("*") else value
    if "*" in stem or len(stem.strip()) < (2 if stem != value else 1):
        raise ValueError("'*' is only allowed at the end, after two or more characters")
    return value


def _check_unique(values: list[str]) -> list[str]:
    if len({normalize(value) for value in values}) != len(values):
        raise ValueError("Repeated terms")
    return values


Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
# Texto literal, nunca una expresión regular. «*» final = prefijo.
Phrase = Annotated[Text, AfterValidator(_check_phrase)]
Phrases = Annotated[list[Phrase], AfterValidator(_check_unique)]
NonNegative = Annotated[float, Field(ge=0)]
Factor = Annotated[float, Field(ge=0, le=1)]
Score = Annotated[int, Field(ge=0, le=100)]
Count = Annotated[int, Field(ge=0)]
Positive = Annotated[int, Field(ge=1)]

WorkMode = Literal["remote", "hybrid", "onsite"]
Criterion = Literal["skills", "experience", "similarity", "role"]
Source = Literal["manual", "email", "api"]
FutureTrigger = Literal["experience_over_limit", "target_salary", "similar_to_accepted"]


def _overlap(first: Iterable[str] | None, second: Iterable[str] | None) -> set[str]:
    return {normalize(v) for v in first or ()} & {normalize(v) for v in second or ()}


class StrictModel(BaseModel):
    model_config = ConfigDict(
        strict=True,
        extra="forbid",
        allow_inf_nan=False,
    )


# --- Parte común: quién es el candidato y qué quiere -------------------------


class CandidateProfile(StrictModel):
    cv: Text | None = None
    skills: Phrases | None = None
    years_experience: NonNegative | None = None
    previous_roles: list[Text] | None = None


class SalaryPreferences(StrictModel):
    """Euros brutos anuales."""

    minimum: Count | None = None
    target: Count | None = None

    @model_validator(mode="after")
    def validate_order(self) -> Self:
        if None not in (self.minimum, self.target) and self.minimum > self.target:
            raise ValueError("Minimum salary must not exceed target salary")
        return self


class JobPreferences(StrictModel):
    objective: Text | None = None
    target_roles: Phrases | None = None
    excluded_roles: Phrases | None = None
    salary: SalaryPreferences = Field(default_factory=SalaryPreferences)
    max_required_years: Count | None = None
    work_modes: list[WorkMode] | None = None
    locations: Phrases | None = None
    excluded_locations: Phrases | None = None

    @model_validator(mode="after")
    def validate_conflicts(self) -> Self:
        if _overlap(self.target_roles, self.excluded_roles):
            raise ValueError("Conflicting target and excluded roles")
        if _overlap(self.locations, self.excluded_locations):
            raise ValueError("Conflicting accepted and excluded locations")
        return self


class SkillGroups(StrictModel):
    target: Phrases | None = None
    base: Phrases | None = None
    avoid: Phrases | None = None
    neutral: Phrases | None = None
    aliases: dict[Phrase, Phrases] = Field(default_factory=dict)

    @model_validator(mode="after")
    def validate_disjoint(self) -> Self:
        groups = (self.target, self.base, self.avoid, self.neutral)
        for first, second in combinations(groups, 2):
            if repeated := _overlap(first, second):
                raise ValueError(f"Skills in more than one group: {sorted(repeated)}")
        return self


# --- Reglas del cliente: cómo se reconoce un título y cómo se puntúa ----------


class TitleMatch(StrictModel):
    """Coincide con una frase de any_of, o con una combinación entera."""

    any_of: Phrases = Field(default_factory=list)
    # Cada combinación es una secuencia de alternativas que aparecen en ese orden.
    sequences: list[Annotated[list[Annotated[Phrases, Field(min_length=1)]],
                              Field(min_length=2)]] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_not_empty(self) -> Self:
        if not self.any_of and not self.sequences:
            raise ValueError("A title match needs at least one phrase or sequence")
        return self


class RoleFamily(StrictModel):
    id: Text
    label: Text
    target: bool
    match: TitleMatch


class PartialRole(StrictModel):
    reason: Text
    family: Text | None = None
    overrides_family: bool = False
    match: TitleMatch


class RoleRules(StrictModel):
    """Las listas ordenadas se evalúan en orden: gana la primera coincidencia."""

    families: list[RoleFamily] | None = None
    partial: list[PartialRole] | None = None
    signals: Phrases | None = None
    soft_excluded: Phrases | None = None
    soft_excluded_unless: Phrases | None = None
    knockout: Phrases | None = None
    title_target: Phrases | None = None
    title_related: Phrases | None = None

    @model_validator(mode="after")
    def validate_references(self) -> Self:
        ids = [family.id for family in self.families or ()]
        if len(set(ids)) != len(ids):
            raise ValueError("Repeated family id")
        unknown = {p.family for p in self.partial or () if p.family} - set(ids)
        if unknown:
            raise ValueError(f"Unknown family: {sorted(unknown)}")
        if self.soft_excluded_unless and not self.soft_excluded:
            raise ValueError("soft_excluded_unless needs soft_excluded")
        return self


class SkillScoring(StrictModel):
    base_factor: Factor
    avoid_penalty: Score
    avoid_max_terms: Count
    min_terms: Positive


class ExperienceScoring(StrictModel):
    points_by_years: Annotated[dict[Count, Score], Field(min_length=1)]
    unknown_points: Score
    domain_terms: Phrases | None = None


class SourcePolicy(StrictModel):
    lead_from: Score | None = None
    require_target_family: bool | None = None
    partial_role: Literal["always_review", "never_discard"] | None = None
    future: bool | None = None


class Freshness(StrictModel):
    notice_after_days: Count | None = None
    no_lead_after_days: Count | None = None


class HistoryWeight(StrictModel):
    full_weight_since: date
    earlier_weight: Factor


class ScoringConfig(StrictModel):
    weights: dict[Criterion, Score] | None = None
    review_from: Score | None = None
    excluded_score: Score | None = None
    sources: dict[Source, SourcePolicy] | None = None
    skills: SkillScoring | None = None
    experience: ExperienceScoring | None = None
    title_related_points: Score | None = None
    salary_bonus: Score | None = None
    freshness: Freshness | None = None
    history: HistoryWeight | None = None
    future_triggers: Annotated[list[FutureTrigger], Field(min_length=1)] | None = None

    @model_validator(mode="after")
    def validate_scores(self) -> Self:
        if self.weights is not None:
            if sum(self.weights.values()) != 100:
                raise ValueError("Weights must sum to 100")
            if self.experience:
                points = [*self.experience.points_by_years.values(),
                          self.experience.unknown_points]
                if max(points) > self.weights.get("experience", 0):
                    raise ValueError("Experience points exceed their weight")
            if (self.title_related_points or 0) > self.weights.get("role", 0):
                raise ValueError("Title points exceed their weight")

        if self.review_from is not None:
            if self.excluded_score is not None and self.excluded_score >= self.review_from:
                raise ValueError("Excluded score must be below review")
            for policy in (self.sources or {}).values():
                if policy.lead_from is not None and self.review_from >= policy.lead_from:
                    raise ValueError("Review must be below lead")
        return self


# --- Perfil completo ----------------------------------------------------------


class Profile(StrictModel):
    # Rango y no Literal[1]: Literal aceptaría true, que en Python es igual a 1.
    schema_version: Annotated[int, Field(ge=1, le=1)]
    candidate: CandidateProfile = Field(default_factory=CandidateProfile)
    preferences: JobPreferences = Field(default_factory=JobPreferences)
    skills: SkillGroups = Field(default_factory=SkillGroups)
    roles: RoleRules = Field(default_factory=RoleRules)
    scoring: ScoringConfig = Field(default_factory=ScoringConfig)

    @model_validator(mode="after")
    def validate_rules(self) -> Self:
        policies = (self.scoring.sources or {}).values()
        families = self.roles.families
        if (families is not None and not any(f.target for f in families)
                and any(p.require_target_family for p in policies)):
            raise ValueError("A source requires a target family and none is marked")

        triggers = self.scoring.future_triggers or ()
        if "experience_over_limit" in triggers and self.preferences.max_required_years is None:
            raise ValueError("experience_over_limit needs max_required_years")
        if "target_salary" in triggers and self.preferences.salary.target is None:
            raise ValueError("target_salary needs a target salary")
        return self

    def unknown_fields(self) -> list[str]:
        """Rutas sin dato confirmado."""
        return list(_unknown(self, ""))

    def missing_to_score(self, source: Source) -> list[str]:
        """Rutas sin las que no se puede puntuar una oferta de esa fuente."""
        weights = self.scoring.weights or {}
        policy = f"scoring.sources.{source}"
        required = ["scoring.weights", "scoring.review_from", "scoring.excluded_score",
                    f"{policy}.lead_from", f"{policy}.require_target_family",
                    f"{policy}.partial_role", f"{policy}.future"]
        if weights.get("skills"):
            required += ["skills.target", "skills.base", "skills.avoid", "scoring.skills"]
        if weights.get("experience"):
            required.append("scoring.experience")
        if weights.get("role"):
            required += ["roles.title_target", "scoring.title_related_points"]
        chosen = (self.scoring.sources or {}).get(source)
        if chosen and chosen.require_target_family:
            required.append("roles.families")
        if chosen and chosen.future:
            required.append("scoring.future_triggers")
        return [path for path in required if _lookup(self, path) is None]


def _unknown(model: BaseModel, prefix: str) -> Iterator[str]:
    for name in type(model).model_fields:
        value = getattr(model, name)
        if value is None:
            yield prefix + name
        elif isinstance(value, BaseModel):
            yield from _unknown(value, f"{prefix}{name}.")
        elif isinstance(value, dict):
            for key, item in value.items():
                if isinstance(item, BaseModel):
                    yield from _unknown(item, f"{prefix}{name}.{key}.")


def _lookup(value: Any, path: str) -> Any:
    for name in path.split("."):
        value = value.get(name) if isinstance(value, dict) else getattr(value, name, None)
        if value is None:
            return None
    return value


def load_profile(path: str | Path) -> Profile:
    return Profile.model_validate_json(Path(path).read_bytes())


# --- Importador del perfil.json que descarga el dashboard ---------------------


class DashboardProfile(StrictModel):
    objetivo: str
    salario_min: Count | None
    anos_max: Count | None
    corte_lead: Score | None
    rumbo: list[str]
    base: list[str]
    resta: list[str]
    neutro: list[str]


def import_dashboard_profile(content: str | bytes) -> Profile:
    """Convierte el perfil.json del dashboard; un campo vacío queda desconocido.

    salario_min es el salario objetivo y corte_lead el corte de la fuente API:
    es lo que contienen esos campos en el generador del dashboard.
    """
    old = DashboardProfile.model_validate_json(content)
    lead = old.corte_lead
    return Profile(
        schema_version=1,
        preferences=JobPreferences(
            objective=old.objetivo.strip() or None,
            salary=SalaryPreferences(target=old.salario_min),
            max_required_years=old.anos_max,
        ),
        skills=SkillGroups(
            target=old.rumbo or None,
            base=old.base or None,
            avoid=old.resta or None,
            neutral=old.neutro or None,
        ),
        scoring=ScoringConfig(
            sources=None if lead is None else {"api": SourcePolicy(lead_from=lead)},
        ),
    )
