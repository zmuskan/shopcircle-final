
"""
ShopCircle — AI Query Interpreter
---------------------------------
Uses a local Ollama model to interpret natural-language shopping requests.

Responsibilities:
1. Extract explicit hard constraints and soft preferences.
2. Produce schema-constrained JSON.
3. Validate and normalize model output.
4. Merge conversational context.
5. Fall back to deterministic parsing when the model is unavailable.

Important:
- The AI interpreter never retrieves or approves products.
- Hard filtering and product ranking remain in the recommendation engine.
- Missing catalogue values must never be treated as satisfying a constraint.
"""

from __future__ import annotations

import json
import logging
import re
import time
from typing import Any, Optional

import requests

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------

OLLAMA_URL = "http://localhost:11434/api/chat"
DEFAULT_MODEL = "llama3.2"

REQUEST_TIMEOUT = (5, 35)

ALLOWED_PREFERENCES = {
    "battery",
    "camera",
    "performance",
    "display",
    "lightweight",
}

# These names match the existing recommendation_engine.py.
HARD_CONSTRAINT_FIELDS = {
    "max_price",
    "min_storage",
    "min_ram",
    "max_weight",
    "5G",
    "NFC",
    "in_stock",
    "water_resistance",
}

# ---------------------------------------------------------------------
# Structured output schema
# ---------------------------------------------------------------------

QUERY_SCHEMA = {
    "type": "object",
    "properties": {
        "max_price": {"type": ["integer", "null"]},
        "min_storage_gb": {"type": ["integer", "null"]},
        "min_ram_gb": {"type": ["integer", "null"]},
        "requires_5g": {"type": ["boolean", "null"]},
        "requires_nfc": {"type": ["boolean", "null"]},
        "max_weight_g": {"type": ["integer", "null"]},
        "min_water_resistance": {"type": ["string", "null"]},
        "availability_required": {"type": ["boolean", "null"]},
        "preferences": {
            "type": "array",
            "items": {
                "type": "string",
                "enum": sorted(ALLOWED_PREFERENCES),
            },
        },
        "clear_constraints": {
            "type": "array",
            "items": {
                "type": "string",
                "enum": [
                    "max_price",
                    "min_storage_gb",
                    "min_ram_gb",
                    "requires_5g",
                    "requires_nfc",
                    "max_weight_g",
                    "min_water_resistance",
                    "availability_required",
                ],
            },
        },
        "remove_preferences": {
            "type": "array",
            "items": {
                "type": "string",
                "enum": sorted(ALLOWED_PREFERENCES),
            },
        },
        "replace_preferences": {"type": "boolean"},
        "clarification_needed": {"type": "boolean"},
        "clarification_question": {"type": "string"},
    },
    "required": [
        "max_price",
        "min_storage_gb",
        "min_ram_gb",
        "requires_5g",
        "requires_nfc",
        "max_weight_g",
        "min_water_resistance",
        "availability_required",
        "preferences",
        "clear_constraints",
        "remove_preferences",
        "replace_preferences",
        "clarification_needed",
        "clarification_question",
    ],
    "additionalProperties": False,
}


SYSTEM_PROMPT = """
You are the query-understanding component of ShopCircle, an AI shopping
assistant for a fictional smartphone catalogue.

Your task is to convert the customer's latest message into structured
shopping intent.

CRITICAL DISTINCTION:

HARD CONSTRAINTS:
Only explicit requirements that a product must satisfy.
Examples:
- "under 20000" -> max_price = 20000
- "at least 256GB storage" -> min_storage_gb = 256
- "8GB RAM or more" -> min_ram_gb = 8
- "5G required" -> requires_5g = true
- "NFC required" -> requires_nfc = true
- "below 180 grams" -> max_weight_g = 180
- "IP68 or better" -> min_water_resistance = "IP68"
- "only phones in stock" -> availability_required = true

SOFT PREFERENCES:
These influence ranking, not eligibility.
Examples:
- "good battery" -> ["battery"]
- "great photos" -> ["camera"]
- "for gaming" -> ["performance"]
- "smooth screen" -> ["display"]
- "something lightweight" -> ["lightweight"]

IMPORTANT INTERPRETATION RULES:

1. Battery capacity is a preference unless a specific minimum mAh
   requirement is explicitly given. The catalogue's battery capacity
   does not establish actual battery runtime.

2. Camera preference must never be interpreted as a megapixel threshold.
   Megapixels alone do not establish image quality.

3. "Good", "better", "preferably", "prioritize" and similar words
   normally express preferences, not hard constraints.

4. Do not invent values, specifications, requirements or preferences.

5. Do not turn an unspecified field into false, zero or an arbitrary value.
   Use null when the customer has not specified it.

6. A number followed by GB RAM is RAM, not storage.
   A number followed by GB storage is storage, not RAM.

7. "At least", "minimum" and "or more" indicate inclusive lower bounds.
   "Under", "below" and "less than" indicate upper price/weight limits.
   Follow the field's defined meaning.

8. Preserve the customer's existing shopping context unless they
   explicitly change or remove a requirement.

9. If the customer says "forget my budget", add "max_price" to
   clear_constraints. Do not silently clear other constraints.

10. If they say "instead prioritize camera over battery", set
    replace_preferences = true and return the new preference list.

11. If they add a preference, return it in preferences.
    If they explicitly remove a preference, use remove_preferences.

12. If the request is too ambiguous to interpret responsibly,
    set clarification_needed = true and provide one focused question.

13. Return only the structured JSON required by the schema.
    Do not add markdown, commentary or explanations.
"""


# ---------------------------------------------------------------------
# Validation helpers
# ---------------------------------------------------------------------

def _is_integer(value: Any) -> bool:
    """Reject booleans, floats and non-numeric values."""
    return isinstance(value, int) and not isinstance(value, bool)


def _positive_integer(value: Any, field: str) -> Optional[int]:
    if value is None:
        return None

    if not _is_integer(value) or value <= 0:
        raise ValueError(f"Invalid {field}: expected a positive integer.")

    return value


def _normalize_water_rating(value: Any) -> Optional[str]:
    if value is None:
        return None

    rating = str(value).upper().replace(" ", "")

    if not re.fullmatch(r"IP\d{2}", rating):
        raise ValueError("Unsupported water-resistance rating.")

    return rating


def _normalize_preferences(values: Any) -> list[str]:
    if not isinstance(values, list):
        raise ValueError("Preferences must be a list.")

    normalized = []

    aliases = {
        "battery_capacity": "battery",
        "battery_life": "battery",
        "photography": "camera",
        "photos": "camera",
        "gaming": "performance",
        "processor": "performance",
        "screen": "display",
        "refresh_rate": "display",
        "weight": "lightweight",
    }

    for value in values:
        if not isinstance(value, str):
            continue

        preference = value.strip().lower()
        preference = aliases.get(preference, preference)

        if preference in ALLOWED_PREFERENCES:
            if preference not in normalized:
                normalized.append(preference)

    return normalized


def validate_model_output(data: Any) -> dict:
    """
    Validate the model response and normalize it to the application's
    internal representation.
    """

    if not isinstance(data, dict):
        raise ValueError("Model output must be a JSON object.")

    required_fields = set(QUERY_SCHEMA["required"])

    if set(data.keys()) != required_fields:
        missing = required_fields - set(data.keys())
        unexpected = set(data.keys()) - required_fields

        raise ValueError(
            f"Schema mismatch. Missing={missing}, unexpected={unexpected}"
        )

    hard = {}

    numeric_fields = {
        "max_price": "max_price",
        "min_storage_gb": "min_storage",
        "min_ram_gb": "min_ram",
        "max_weight_g": "max_weight",
    }

    for source, destination in numeric_fields.items():
        value = data[source]

        if value is not None:
            value = _positive_integer(value, source)
            hard[destination] = value

    boolean_fields = {
        "requires_5g": "5G",
        "requires_nfc": "NFC",
    }

    for source, destination in boolean_fields.items():
        value = data[source]

        if value is not None:
            if not isinstance(value, bool):
                raise ValueError(f"{source} must be boolean or null.")

            hard[destination] = value

    if data["availability_required"] is not None:
        if not isinstance(data["availability_required"], bool):
            raise ValueError("availability_required must be boolean or null.")

        if data["availability_required"]:
            hard["in_stock"] = True

    water_rating = _normalize_water_rating(
        data["min_water_resistance"]
    )

    if water_rating:
        hard["water_resistance"] = water_rating

    clear_constraints = data["clear_constraints"]

    if not isinstance(clear_constraints, list):
        raise ValueError("clear_constraints must be a list.")

    source_to_internal = {
        "max_price": "max_price",
        "min_storage_gb": "min_storage",
        "min_ram_gb": "min_ram",
        "requires_5g": "5G",
        "requires_nfc": "NFC",
        "max_weight_g": "max_weight",
        "min_water_resistance": "water_resistance",
        "availability_required": "in_stock",
    }

    for field in clear_constraints:
        if field not in source_to_internal:
            raise ValueError(f"Unsupported constraint removal: {field}")

    preferences = _normalize_preferences(data["preferences"])
    remove_preferences = _normalize_preferences(
        data["remove_preferences"]
    )

    if not isinstance(data["replace_preferences"], bool):
        raise ValueError("replace_preferences must be boolean.")

    if not isinstance(data["clarification_needed"], bool):
        raise ValueError("clarification_needed must be boolean.")

    question = data["clarification_question"]

    if not isinstance(question, str):
        raise ValueError("clarification_question must be a string.")

    return {
        "hard": hard,
        "preferences": preferences,
        "clear_constraints": [
            source_to_internal[field] for field in clear_constraints
        ],
        "remove_preferences": remove_preferences,
        "replace_preferences": data["replace_preferences"],
        "needs_clarification": data["clarification_needed"],
        "clarification_question": question.strip(),
    }


# ---------------------------------------------------------------------
# Context management
# ---------------------------------------------------------------------


def _has_explicit_keyword(query: str, keywords: tuple[str, ...]) -> bool:
    """Return True when the user's latest message clearly references a field."""
    lowered = query.lower()
    return any(keyword in lowered for keyword in keywords)


def _normalise_context_hard_values(current_hard: dict) -> dict:
    """Keep only field names used by the recommendation engine."""
    return {
        key: value
        for key, value in current_hard.items()
        if key in HARD_CONSTRAINT_FIELDS
    }


def _prefers(query: str, preference: str) -> bool:
    """Return True when a preference is explicitly expressed in the query."""
    lowered = query.lower()
    keywords = {
        "battery": ("battery", "battery capacity", "battery life", "power"),
        "camera": ("camera", "photos", "photography", "shots"),
        "performance": ("performance", "gaming", "processor", "speed"),
        "display": ("display", "screen", "refresh", "smooth screen"),
        "lightweight": ("lightweight", "light", "compact", "portable"),
    }
    return any(keyword in lowered for keyword in keywords.get(preference, ()))


def _has_explicit_removal(query: str) -> bool:
    """Return True when the user explicitly removes a prior requirement."""
    lowered = query.lower()
    removal_words = (
        "forget",
        "remove",
        "clear",
        "drop",
        "no longer",
        "not anymore",
        "don't want",
        "do not want",
        "without",
    )
    return any(word in lowered for word in removal_words)


def _has_explicit_priority_shift(query: str) -> bool:
    """Return True when the user explicitly prioritises one preference over others."""
    lowered = query.lower()
    priority_words = (
        "instead",
        "rather than",
        "prioritize",
        "prioritise",
        "prefer",
        "more than",
        "matters more than",
    )
    return any(word in lowered for word in priority_words)


def merge_context(
    current: dict,
    previous_context: Optional[dict] = None,
    query: str = "",
) -> dict:
    """
    Merge newly extracted intent with the previous shopping context.

    Explicitly supplied new constraints override previous values.
    Explicit removals clear previous values.
    """

    previous_context = previous_context or {}
    query = str(query or "").strip()
    query_lower = query.lower()

    previous_hard = previous_context.get("hard", {})
    previous_preferences = previous_context.get("preferences", [])

    merged_hard = {
        key: value
        for key, value in previous_hard.items()
        if key in HARD_CONSTRAINT_FIELDS
    }
    merged_preferences = _normalize_preferences(previous_preferences)

    field_keywords = {
        "max_price": ("budget", "price", "under", "below", "₹", "rupee"),
        "min_storage": ("storage", "internal memory"),
        "min_ram": ("ram",),
        "5G": ("5g",),
        "NFC": ("nfc",),
        "max_weight": ("weight", "grams", "gram"),
        "water_resistance": ("water resistance", "ip"),
        "in_stock": ("in stock", "availability", "available"),
    }

    if _has_explicit_removal(query):
        for field in current.get("clear_constraints", []):
            keywords = field_keywords.get(field, ())
            if any(keyword in query_lower for keyword in keywords):
                merged_hard.pop(field, None)

    explicit_changes = set()
    explicit_preferences = set(merged_preferences)

    for field, value in current.get("hard", {}).items():
        keywords = field_keywords.get(field, ())
        if any(keyword in query_lower for keyword in keywords):
            if value is False and field not in explicit_changes:
                continue
            explicit_changes.add(field)
            merged_hard[field] = value

    # Only keep hard constraint values when the user explicitly mentions the field.
    for field, value in _normalise_context_hard_values(current.get("hard", {})).items():
        if field in explicit_changes:
            continue
        if field in field_keywords and any(
            keyword in query_lower for keyword in field_keywords[field]
        ):
            merged_hard[field] = value

    accepted_preferences = [
        preference
        for preference in _normalize_preferences(current.get("preferences", []))
        if _prefers(query, preference)
    ]

    if (
        current.get("replace_preferences")
        and accepted_preferences
        and _has_explicit_priority_shift(query)
    ):
        merged_preferences = list(accepted_preferences)
    else:
        if _has_explicit_removal(query):
            for preference in current.get("remove_preferences", []):
                if (
                    preference in explicit_preferences
                    and _prefers(query, preference)
                ):
                    if preference in merged_preferences:
                        merged_preferences.remove(preference)

        for preference in accepted_preferences:
            if preference not in merged_preferences:
                merged_preferences.append(preference)

    return {
        "hard": merged_hard,
        "preferences": merged_preferences,
        "original_query": query,
        "needs_clarification": current.get(
            "needs_clarification", False
        ),
        "clarification_question": current.get(
            "clarification_question", ""
        ),
    }


# ---------------------------------------------------------------------
# Deterministic fallback
# ---------------------------------------------------------------------

def _fallback_parse(query: str) -> dict:
    """
    Use the existing regex parser when Ollama is unavailable or produces
    invalid output. This keeps the application usable.
    """

    try:
        from src.query_parser import parse_query

        parsed = parse_query(query)

        return {
            "hard": parsed.get("hard", {}),
            "preferences": _normalize_preferences(
                parsed.get("preferences", [])
            ),
            "clear_constraints": [],
            "remove_preferences": [],
            "replace_preferences": False,
            "needs_clarification": parsed.get(
                "needs_clarification", False
            ),
            "clarification_question": (
                "Could you clarify your budget and the features "
                "that matter most?"
            ),
        }

    except Exception:
        logger.exception("Deterministic query parser failed.")

        return {
            "hard": {},
            "preferences": [],
            "clear_constraints": [],
            "remove_preferences": [],
            "replace_preferences": False,
            "needs_clarification": True,
            "clarification_question": (
                "Could you specify your budget and the phone features "
                "that matter most?"
            ),
        }


# ---------------------------------------------------------------------
# Ollama client
# ---------------------------------------------------------------------

class AIQueryInterpreter:
    def __init__(
        self,
        model: str = DEFAULT_MODEL,
        base_url: str = OLLAMA_URL,
        timeout: tuple[int, int] = REQUEST_TIMEOUT,
    ):
        self.model = model
        self.base_url = base_url
        self.timeout = timeout

    def is_available(self) -> bool:
        """Check whether the local Ollama server is reachable."""

        try:
            response = requests.get(
                self.base_url.replace("/api/chat", "/api/tags"),
                timeout=3,
            )
            response.raise_for_status()

            models = response.json().get("models", [])

            return any(
                model.get("name", "").split(":")[0] == self.model
                for model in models
            )

        except requests.RequestException:
            logger.warning("Ollama is unavailable.")
            return False

    def _call_ollama(
        self,
        query: str,
        previous_context: Optional[dict] = None,
    ) -> dict:

        context = previous_context or {
            "hard": {},
            "preferences": [],
        }

        user_prompt = f"""
CURRENT SHOPPING CONTEXT:
{json.dumps(context, ensure_ascii=False)}

CUSTOMER'S LATEST MESSAGE:
{query}

Interpret the latest message.

Return the full structured interpretation of the latest message.
Use clear_constraints and remove_preferences only when the customer
explicitly removes an earlier requirement or preference.

Preserve previous requirements that have not been changed.
Do not invent product specifications.
"""

        payload = {
            "model": self.model,
            "stream": False,
            "format": QUERY_SCHEMA,
            "messages": [
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT,
                },
                {
                    "role": "user",
                    "content": user_prompt,
                },
            ],
            "options": {
                "temperature": 0,
                "num_predict": 300,
            },
        }

        response = requests.post(
            self.base_url,
            json=payload,
            timeout=self.timeout,
        )

        response.raise_for_status()

        result = response.json()

        content = result.get("message", {}).get("content")

        if not content:
            raise ValueError("Ollama returned an empty response.")

        try:
            data = json.loads(content)
        except json.JSONDecodeError as exc:
            raise ValueError(
                "Ollama returned invalid JSON."
            ) from exc

        validated = validate_model_output(data)

        # Metrics are retained for evaluation and diagnostics.
        validated["metrics"] = {
            "model": self.model,
            "total_duration_ms": (
                result.get("total_duration", 0) / 1_000_000
            ),
            "prompt_tokens": result.get("prompt_eval_count", 0),
            "generated_tokens": result.get("eval_count", 0),
            "generation_duration_ms": (
                result.get("eval_duration", 0) / 1_000_000
            ),
        }

        return validated

    def interpret(
        self,
        query: str,
        previous_context: Optional[dict] = None,
    ) -> dict:
        """
        Public interface.

        Returns a dictionary compatible with the existing ShopCircle
        recommendation architecture.
        """

        query = str(query).strip()

        if not query:
            return {
                "hard": {},
                "preferences": [],
                "original_query": query,
                "needs_clarification": True,
                "clarification_question": (
                    "What kind of smartphone are you looking for?"
                ),
                "context": previous_context or {
                    "hard": {},
                    "preferences": [],
                },
                "ai_used": False,
                "fallback_used": False,
                "metrics": {},
            }

        start = time.perf_counter()

        try:
            current = self._call_ollama(
                query,
                previous_context,
            )

            metrics = current.pop("metrics", {})

            fallback_used = False
            ai_used = True

        except (
            requests.RequestException,
            ValueError,
            KeyError,
            TypeError,
        ) as exc:

            logger.warning(
                "AI interpretation failed; using deterministic fallback: %s",
                exc,
            )

            current = _fallback_parse(query)
            metrics = {}
            fallback_used = True
            ai_used = False

        current["original_query"] = query

        merged = merge_context(
            current,
            previous_context,
            query=query,
        )

        elapsed_ms = round(
            (time.perf_counter() - start) * 1000,
            2,
        )

        return {
            "hard": merged["hard"],
            "preferences": merged["preferences"],
            "original_query": query,
            "needs_clarification": merged["needs_clarification"],
            "clarification_question": merged["clarification_question"],
            "context": {
                "hard": merged["hard"],
                "preferences": merged["preferences"],
            },
            "ai_used": ai_used,
            "fallback_used": fallback_used,
            "metrics": {
                **metrics,
                "total_interpretation_ms": elapsed_ms,
            },
        }


# ---------------------------------------------------------------------
# Convenience function
# ---------------------------------------------------------------------

_interpreter: Optional[AIQueryInterpreter] = None


def interpret_query(
    query: str,
    previous_context: Optional[dict] = None,
) -> dict:
    """
    Convenience function for use from app.py.
    """

    global _interpreter

    if _interpreter is None:
        _interpreter = AIQueryInterpreter()

    return _interpreter.interpret(
        query,
        previous_context,
    )
