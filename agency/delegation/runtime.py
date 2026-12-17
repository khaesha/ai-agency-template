"""Load and validate project-specific external model and runtime limits."""

import json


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
    maximum = config.get("max_timeout_seconds")
    if type(maximum) is not int or maximum < 1:
        raise ValueError("max_timeout_seconds must be a positive integer")
    providers = config.get("providers")
    if not isinstance(providers, dict) or provider not in providers:
        raise ValueError(f"Missing external runtime provider: {provider}")
    provider_config = providers[provider]
    if not isinstance(provider_config, dict) or not isinstance(provider_config.get("models"), dict):
        raise ValueError(f"Missing model routing for {provider}")

    required_tier = ROLE_TIERS.get(role)
    if required_tier and tier and tier != required_tier:
        raise ValueError(f"{role} requires the {required_tier} tier")
    if not required_tier and not tier:
        raise ValueError(f"--tier is required for {role}")
    selected_tier = required_tier or tier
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
    timeout = maximum if timeout_override is None else timeout_override
    if timeout < 1 or timeout > maximum:
        raise ValueError(f"--timeout must be between 1 and {maximum} seconds")
    return selected_tier, model, timeout
