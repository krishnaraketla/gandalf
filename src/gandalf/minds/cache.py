"""Per-model prompt-cache capabilities. The minds consult this so a system prompt lands in a
field the provider actually caches (e.g. developer message on GPT-6.2, not top-level instructions).

Rows are from provider docs as of 2026-12-17 — not guesses. Prefix match on model id (longest wins).
"""

from dataclasses import dataclass
from typing import Literal

SystemSlot = Literal["instructions", "developer", "system", "system_instruction"]
OptIn = Literal["none_implicit", "cache_control", "explicit_cache_api", "prompt_cache_options"]


@dataclass(frozen=True)
class CacheCapability:
    """What a model family caches, how to opt in, and how hits show up in usage."""

    match: str  # model id prefix, longest match wins
    provider: str
    system_slot: SystemSlot  # where the reusable system prompt must go
    tools_in_prefix: bool  # tool / function defs participate in the cached prefix
    opt_in: OptIn
    min_prefix_tokens: int  # floor before a write/hit is eligible
    report_read: str  # usage path for cache-read tokens
    report_write: str  # usage path for cache-write tokens ("" if not reported)
    notes: str
    source: str


# Ordered longest-first for stable matching. Keep notes short; source is the authority.
CAPABILITIES: tuple[CacheCapability, ...] = (
    # ——— OpenAI ———
    # https://developers.openai.com/api/docs/guides/prompt-caching
    # https://developers.openai.com/api/docs/guides/latest-model
    CacheCapability(
        match="gpt-6.2",
        provider="openai",
        system_slot="developer",
        tools_in_prefix=True,
        opt_in="none_implicit",  # implicit by default; explicit via prompt_cache_options on 5.6+
        min_prefix_tokens=1024,  # GPT-5.6+ floor; 6.2 inherits it
        report_read="usage.input_tokens_details.cached_tokens",
        report_write="usage.input_tokens_details.cache_write_tokens",
        notes=("Top-level Responses `instructions` are appended after `input` and are never "
               "prompt-cached — put reusable system text in a leading `developer` message in "
               "`input`. Tools and schema in the prefix are cacheable. Hidden OpenAI system "
               "tokens do not count toward the 1024 minimum."),
        source="https://developers.openai.com/api/docs/guides/prompt-caching",
    ),
    CacheCapability(
        match="gpt-5.4",
        provider="openai",
        system_slot="instructions",
        tools_in_prefix=True,
        opt_in="none_implicit",
        min_prefix_tokens=1024,  # pre-5.6 floor varies with tools/images/schemas; commonly ~1024
        report_read="usage.input_tokens_details.cached_tokens",
        report_write="usage.input_tokens_details.cache_write_tokens",
        notes=("Pre-GPT-6.2: top-level `instructions` are part of the cacheable prefix. "
               "Optional `prompt_cache_key` / `prompt_cache_retention` help routing and TTL. "
               "Exact minimum varies with request settings (tools, images, output schema)."),
        source="https://developers.openai.com/api/docs/guides/prompt-caching",
    ),
    CacheCapability(
        match="gpt-5-nano",
        provider="openai",
        system_slot="instructions",
        tools_in_prefix=True,
        opt_in="none_implicit",
        min_prefix_tokens=1024,
        report_read="usage.input_tokens_details.cached_tokens",
        report_write="usage.input_tokens_details.cache_write_tokens",
        notes="Same Responses prefix rules as other GPT-5.x models before the 6.2 instructions change.",
        source="https://developers.openai.com/api/docs/guides/prompt-caching",
    ),
    CacheCapability(
        match="gpt-5",
        provider="openai",
        system_slot="instructions",
        tools_in_prefix=True,
        opt_in="none_implicit",
        min_prefix_tokens=1024,
        report_read="usage.input_tokens_details.cached_tokens",
        report_write="usage.input_tokens_details.cache_write_tokens",
        notes="Catch-all for other GPT-5.* ids; prefer a tighter match when one exists.",
        source="https://developers.openai.com/api/docs/guides/prompt-caching",
    ),
    # ——— Anthropic Claude ———
    # https://platform.claude.com/docs/en/build-with-claude/prompt-caching
    CacheCapability(
        match="claude-opus-5-5",
        provider="anthropic",
        system_slot="system",
        tools_in_prefix=True,
        opt_in="cache_control",
        min_prefix_tokens=512,
        report_read="usage.cache_read_input_tokens",
        report_write="usage.cache_creation_input_tokens",
        notes=("Prefix order: tools → system → messages. Mark `cache_control` on the last "
               "static block (or top-level automatic caching). Below 512 tokens, requests "
               "succeed but are not cached."),
        source="https://platform.claude.com/docs/en/build-with-claude/prompt-caching",
    ),
    CacheCapability(
        match="claude-opus-5",
        provider="anthropic",
        system_slot="system",
        tools_in_prefix=True,
        opt_in="cache_control",
        min_prefix_tokens=512,
        report_read="usage.cache_read_input_tokens",
        report_write="usage.cache_creation_input_tokens",
        notes="Same 512-token floor as Opus 5.5 / Sonnet 5.5 / Haiku 5.5 on Anthropic platforms.",
        source="https://platform.claude.com/docs/en/build-with-claude/prompt-caching",
    ),
    CacheCapability(
        match="claude-sonnet-5-5",
        provider="anthropic",
        system_slot="system",
        tools_in_prefix=True,
        opt_in="cache_control",
        min_prefix_tokens=512,
        report_read="usage.cache_read_input_tokens",
        report_write="usage.cache_creation_input_tokens",
        notes="tools → system → messages; requires cache_control (or automatic top-level).",
        source="https://platform.claude.com/docs/en/build-with-claude/prompt-caching",
    ),
    CacheCapability(
        match="claude-sonnet-5",
        provider="anthropic",
        system_slot="system",
        tools_in_prefix=True,
        opt_in="cache_control",
        min_prefix_tokens=1024,
        report_read="usage.cache_read_input_tokens",
        report_write="usage.cache_creation_input_tokens",
        notes="Claude Sonnet 5 (and Sonnet 4.6) floor is 1024 tokens.",
        source="https://platform.claude.com/docs/en/build-with-claude/prompt-caching",
    ),
    CacheCapability(
        match="claude-haiku-5-5",
        provider="anthropic",
        system_slot="system",
        tools_in_prefix=True,
        opt_in="cache_control",
        min_prefix_tokens=512,
        report_read="usage.cache_read_input_tokens",
        report_write="usage.cache_creation_input_tokens",
        notes="512-token floor on Anthropic platforms; Haiku 4.5 was 4096.",
        source="https://platform.claude.com/docs/en/build-with-claude/prompt-caching",
    ),
    CacheCapability(
        match="claude-haiku-4-5",
        provider="anthropic",
        system_slot="system",
        tools_in_prefix=True,
        opt_in="cache_control",
        min_prefix_tokens=4096,
        report_read="usage.cache_read_input_tokens",
        report_write="usage.cache_creation_input_tokens",
        notes="Older Haiku line; 4096-token minimum.",
        source="https://platform.claude.com/docs/en/build-with-claude/prompt-caching",
    ),
    CacheCapability(
        match="claude-opus-4",
        provider="anthropic",
        system_slot="system",
        tools_in_prefix=True,
        opt_in="cache_control",
        min_prefix_tokens=1024,  # Opus 4 / 4.1; Opus 4.5/4.6 are 4096 — tighten match if needed
        report_read="usage.cache_read_input_tokens",
        report_write="usage.cache_creation_input_tokens",
        notes="Opus 4 / 4.1: 1024. Opus 4.5 and 4.6: 4096 — use a tighter match when pricing those.",
        source="https://platform.claude.com/docs/en/build-with-claude/prompt-caching",
    ),
    CacheCapability(
        match="claude-",
        provider="anthropic",
        system_slot="system",
        tools_in_prefix=True,
        opt_in="cache_control",
        min_prefix_tokens=1024,
        report_read="usage.cache_read_input_tokens",
        report_write="usage.cache_creation_input_tokens",
        notes="Fallback for other Claude ids; check Anthropic's per-model table for the real floor.",
        source="https://platform.claude.com/docs/en/build-with-claude/prompt-caching",
    ),
    # ——— Google Gemini ———
    # https://aistudio.google.com/docs/caching
    # https://aistudio.google.com/docs/optimization
    CacheCapability(
        match="gemini-4",
        provider="gcp.gemini",
        system_slot="system_instruction",
        tools_in_prefix=True,
        opt_in="none_implicit",
        min_prefix_tokens=4096,
        report_read="usage.total_cached_tokens / usage_metadata.cached_content_token_count",
        report_write="",  # implicit writes not separately billed until 2027-01-12
        notes=("Implicit only on Gemini 4 (no explicit cache objects). System instruction and "
               "tools are part of the shared prefix. Put stable content first."),
        source="https://aistudio.google.com/docs/caching",
    ),
    CacheCapability(
        match="gemini-3.8-flash",
        provider="gcp.gemini",
        system_slot="system_instruction",
        tools_in_prefix=True,
        opt_in="none_implicit",
        min_prefix_tokens=4096,
        report_read="usage_metadata.cached_content_token_count",
        report_write="",
        notes="Implicit default; explicit caches still available on generateContent for Gemini 3.",
        source="https://aistudio.google.com/docs/caching",
    ),
    CacheCapability(
        match="gemini-3.6-flash",
        provider="gcp.gemini",
        system_slot="system_instruction",
        tools_in_prefix=True,
        opt_in="none_implicit",
        min_prefix_tokens=4096,
        report_read="usage_metadata.cached_content_token_count",
        report_write="",
        notes="Same Gemini 3 Flash floor as 3.8.",
        source="https://aistudio.google.com/docs/caching",
    ),
    CacheCapability(
        match="gemini-3.7-flash",
        provider="gcp.gemini",
        system_slot="system_instruction",
        tools_in_prefix=True,
        opt_in="none_implicit",
        min_prefix_tokens=4096,
        report_read="usage_metadata.cached_content_token_count",
        report_write="",
        notes="Treated with other Gemini 3 Flash models (4096-token implicit floor).",
        source="https://aistudio.google.com/docs/optimization",
    ),
    CacheCapability(
        match="gemini-3.1-pro",
        provider="gcp.gemini",
        system_slot="system_instruction",
        tools_in_prefix=True,
        opt_in="none_implicit",
        min_prefix_tokens=4096,
        report_read="usage_metadata.cached_content_token_count",
        report_write="",
        notes="Gemini 3 Pro Preview; explicit caching available on generateContent.",
        source="https://aistudio.google.com/docs/caching",
    ),
    CacheCapability(
        match="gemini-3",
        provider="gcp.gemini",
        system_slot="system_instruction",
        tools_in_prefix=True,
        opt_in="none_implicit",
        min_prefix_tokens=4096,
        report_read="usage_metadata.cached_content_token_count",
        report_write="",
        notes="Catch-all Gemini 3.*; prefer a tighter Flash/Pro match when present.",
        source="https://aistudio.google.com/docs/optimization",
    ),
    CacheCapability(
        match="gemini-2.5-flash",
        provider="gcp.gemini",
        system_slot="system_instruction",
        tools_in_prefix=True,
        opt_in="none_implicit",
        min_prefix_tokens=2048,  # current AI Studio optimization floor for Gemini 2.5
        report_read="usage_metadata.cached_content_token_count",
        report_write="",
        notes=("Implicit caching on by default; system instruction is part of the prefix. "
               "Older May 2025 blog listed Flash at 1024 — current docs use 2048 for 2.5."),
        source="https://aistudio.google.com/docs/optimization",
    ),
    CacheCapability(
        match="gemini-2.5-pro",
        provider="gcp.gemini",
        system_slot="system_instruction",
        tools_in_prefix=True,
        opt_in="none_implicit",
        min_prefix_tokens=2048,
        report_read="usage_metadata.cached_content_token_count",
        report_write="",
        notes=("Implicit default; explicit CachedContent API still available. Forum notes once "
               "listed Pro at 4096 — AI Studio optimization page now says 2048 for Gemini 2.5."),
        source="https://aistudio.google.com/docs/optimization",
    ),
    CacheCapability(
        match="gemini-2.5",
        provider="gcp.gemini",
        system_slot="system_instruction",
        tools_in_prefix=True,
        opt_in="none_implicit",
        min_prefix_tokens=2048,
        report_read="usage_metadata.cached_content_token_count",
        report_write="",
        notes="Fallback for other gemini-2.5.* ids.",
        source="https://aistudio.google.com/docs/optimization",
    ),
)


def for_model(model: str) -> CacheCapability | None:
    """Longest prefix match in CAPABILITIES, or None when the model is unknown."""
    name = (model or "").strip().lower()
    if not name:
        return None
    hits = [row for row in CAPABILITIES if name.startswith(row.match)]
    if not hits:
        return None
    return max(hits, key=lambda row: len(row.match))


def openai_messages(model: str, system: str, prompt: str) -> dict:
    """Kwargs for Responses `parse` / `create`: put system where this model caches it."""
    cap = for_model(model)
    if cap is not None and cap.system_slot == "developer":
        return {
            "input": [
                {"role": "developer", "content": [{"type": "input_text", "text": system}]},
                {"role": "user", "content": prompt},
            ],
        }
    return {"instructions": system, "input": prompt}


def claude_system(model: str, system: str):
    """System argument for Messages API. Marks cache_control when the table says to opt in."""
    cap = for_model(model)
    if cap is not None and cap.opt_in == "cache_control":
        return [{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}]
    return system


def gemini_messages(model: str, system: str, prompt: str) -> list[dict]:
    """Chat-completions messages: system role maps to systemInstruction (part of Gemini's prefix)."""
    return [{"role": "system", "content": system}, {"role": "user", "content": prompt}]
