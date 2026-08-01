# ADR 0003: Pluggable AI Provider Abstraction Strategy (`AIProviderPort`)

- **Status**: Accepted
- **Date**: 2026-08-01
- **Deciders**: Solution Architect, Senior Staff Software Engineer

---

## 1. Context & Problem Statement

The core intelligence layer of the AI Code Review Platform relies on Large Language Models to perform context-aware code analysis, vulnerability detection, and code replacement suggestions. The primary launch provider is the **Anthropic Claude API** (via the official Python SDK).

However, hardcoding Anthropic SDK calls or Claude-specific prompt logic directly into core application use cases presents critical business and technical risks:
1. **Vendor Lock-In**: If Anthropic API changes API syntax or if the enterprise customer requires an alternative provider (e.g., OpenAI, custom self-hosted LLM, Azure OpenAI), refactoring hardcoded SDK calls across application code would be costly and error-prone.
2. **Provider Failures**: Outages or severe rate-limiting on a single AI provider could paralyze the code review pipeline without fallback capabilities (`NFR-012`).
3. **Pydantic Validation Coupling**: Output parsing must guarantee valid JSON structure regardless of which LLM provider generates the text response (`FR-016`).

---

## 2. Decision

We decide to isolate all AI model interactions behind an abstract domain port interface (`AIProviderPort`) defined in `domain/ports/ai_provider.py`.

### Port Specification & Adapter Design
1. **Domain Interface Port (`AIProviderPort`)**:
   - Pure Python protocol defining standard analysis methods: `async def analyze_diff(self, request: AIReviewRequest) -> list[AIReviewFinding]:`.
   - Completely independent of Anthropic, OpenAI, or HTTP libraries.
2. **Primary Adapter (`AnthropicClaudeAdapter`)**:
   - Resides in `infrastructure/external/anthropic_adapter.py`.
   - Encapsulates Anthropic Messages API calls, prompt construction, and exponential backoff retry logic.
3. **Structured Validation Layer**:
   - Validates AI response payloads against Pydantic output schemas (`FR-016`).
   - Rejects hallucinated file/line references and retries invalid outputs up to 2 times with validation error feedback.
4. **Zero Code-Change Provider Switching**:
   - Provider selection is driven strictly by environment configuration (`AI_PROVIDER=anthropic` vs `AI_PROVIDER=openai`).
   - Changing providers requires zero modifications to `domain` or `application` use cases.

---

## 3. Consequences & Trade-offs

### Positive Consequences:
- **Vendor Independence**: Enables seamless switching or multi-provider fallback (e.g. Anthropic primary -> OpenAI fallback) without altering business logic (`FR-014`).
- **Mockability**: Simplifies unit testing via in-memory fake providers (`FakeAIProvider`) returning deterministic finding fixtures (`Phase 21`).
- **Resilience**: Centralizes circuit breaking, rate-limit retries, and fallback to static analysis inside the adapter layer (`NFR-012`).

### Negative Consequences / Trade-offs:
- **Prompt Standardization Constraint**: System prompts must be generalized to work across model providers rather than exploiting provider-specific proprietary features.

---

## 4. Requirement Traceability
- **Phase 1 Requirements**: `FR-014` (Pluggable AI Provider Abstraction), `FR-015` (Prompt Construction), `FR-016` (Structured AI Finding Validation), `NFR-012` (Resilience & Exponential Backoff).
- **Phase 2 Design**: System Design Section 2.5 & Integration Contracts Section 4.
