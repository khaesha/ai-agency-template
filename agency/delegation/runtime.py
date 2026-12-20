"""Load and validate project-specific external model and runtime limits."""

import json


ROLES = {
    "explorer", "planner", "backend", "frontend", "devops",
    "technical-writer", "code-reviewer", "qa", "security-audit",
}
ROLE_TIERS = {
    "explorer": "standard",
    "planner": "advanced",
    "code-reviewer": "advanced",
    "security-audit": "advanced",
}


def resolve(path, provider, role, tier, model_override, timeout_override):
    try:
        config = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise ValueError(f"Cannot read external runtime config {path}: {error}") from error
    if not isinstance(config, dict) or config.get("version") != 1:
        raise ValueError("External runtime config must have version 1")
    external_roles = config.get("external_roles")
    if not isinstance(external_roles, list) or not external_roles:
        raise ValueError("external_roles must be a non-empty list of role names")
    for allowed_role in external_roles:
        if not isinstance(allowed_role, str) or allowed_role not in ROLES:
            raise ValueError(f"Invalid role in external_roles: {allowed_role}")
    if role not in external_roles:
        raise ValueError(
            f"External delegation is not enabled for role {role}; "
            f"enabled roles: {', '.join(external_roles)}"
        )
    maximum = config.get("max_timeout_seconds")
    if type(maximum) is not int or maximum < 1:
        raise ValueError("max_timeout_seconds must be a positive integer")
    timeout_defaults = config.get("timeout_seconds")
    if not isinstance(timeout_defaults, dict) or set(timeout_defaults) != {"standard", "advanced"}:
        raise ValueError("timeout_seconds must define standard and advanced")
    for value in timeout_defaults.values():
        if type(value) is not int or value < 1 or value > maximum:
            raise ValueError("timeout_seconds values must be positive integers up to max_timeout_seconds")
    providers = config.get("providers")
    if not isinstance(providers, dict) or provider not in providers:
        raise ValueError(f"Missing external runtime provider: {provider}")
    provider_config = providers[provider]
    if not isinstance(provider_config, dict) or not isinstance(provider_config.get("models"), dict):
        raise ValueError(f"Missing model routing for {provider}")
    effort_routes = provider_config.get("efforts", {})
    if not isinstance(effort_routes, dict):
        raise ValueError(f"Invalid effort routing for {provider}")
    for model_id, level in effort_routes.items():
        if not isinstance(model_id, str) or not model_id.strip() or not isinstance(level, str) or not level.strip():
            raise ValueError(f"{provider} efforts must map model IDs to effort levels")

    required_tier = ROLE_TIERS.get(role)
    if required_tier and tier and tier != required_tier:
        raise ValueError(f"{role} requires the {required_tier} tier")
    if not required_tier and not tier:
        raise ValueError(f"--tier is required for {role}")
    selected_tier = required_tier or tier
    limits_config = config.get("limits")
    if not isinstance(limits_config, dict) or not isinstance(limits_config.get(provider), dict):
        raise ValueError(f"Missing external runtime limits: {provider}")
    limits = limits_config[provider].get(selected_tier)
    if not isinstance(limits, dict) or not limits:
        raise ValueError(f"Missing {selected_tier} limits for {provider}")
    for name, value in limits.items():
        if type(value) is not int or value < 1:
            raise ValueError(f"{provider} {selected_tier} limit {name} must be a positive integer")
    role_routes = provider_config.get("roles", {})
    if not isinstance(role_routes, dict):
        raise ValueError(f"Invalid role routing for {provider}")
    role_models = role_routes.get(role, {})
    if not isinstance(role_models, dict):
        raise ValueError(f"Invalid model routing for {provider}/{role}")
    model = model_override or role_models.get(selected_tier) or provider_config["models"].get(selected_tier)
    if not isinstance(model, str) or not model.strip():
        raise ValueError(
            f"No {selected_tier} model configured for {provider}; "
            "set it in agency/delegation/runtime.json or pass --model"
        )
    if model != model.strip():
        raise ValueError("Model ID must not have surrounding whitespace")
    free_only = provider_config.get("free_only", False)
    if type(free_only) is not bool:
        raise ValueError(f"free_only must be a boolean for {provider}")
    if free_only and not (model.startswith("opencode/") and model.endswith("-free")):
        raise ValueError(f"{provider} is configured for free models only: {model}")
    effort = effort_routes.get(model)
    if effort is None:
        effort = {"standard": "low", "advanced": "medium"}[selected_tier]
    timeout = timeout_defaults[selected_tier] if timeout_override is None else timeout_override
    if timeout < 1 or timeout > maximum:
        raise ValueError(f"--timeout must be between 1 and {maximum} seconds")
    return selected_tier, model, timeout, limits, effort
