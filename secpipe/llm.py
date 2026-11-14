"""LLM backends.

  openai     any OpenAI-compatible chat endpoint: vLLM / Ollama / LM Studio on the lab PC, or cloud APIs
             env: SECPIPE_BASE_URL (e.g. http://labpc:8000/v1), SECPIPE_API_KEY (any string for vLLM),
                  SECPIPE_MODEL (e.g. Qwen/Qwen2.5-Coder-32B-Instruct)
  anthropic  Anthropic Messages API (env ANTHROPIC_API_KEY, SECPIPE_MODEL)
  mock       deterministic offline backend for pipeline tests: first answer = a functionally-plausible
             insecure mutant of the golden (if one exists), answers after feedback = the golden design.
"""
import os, random, time


class Backend:
    name = "base"

    def chat(self, messages, temperature=0.6, max_tokens=8192, seed=None):
        raise NotImplementedError


class OpenAIBackend(Backend):
    name = "openai"

    def __init__(self, model=None, base_url=None, api_key=None, extra_body=None):
        from openai import OpenAI
        self.model = model or os.environ["SECPIPE_MODEL"]
        self.client = OpenAI(base_url=base_url or os.environ.get("SECPIPE_BASE_URL"),
                             api_key=api_key or os.environ.get("SECPIPE_API_KEY", "EMPTY"),
                             timeout=float(os.environ.get("SECPIPE_TIMEOUT", "600")), max_retries=0)
        # optional JSON passed through to the server, e.g. {"chat_template_kwargs": {"enable_thinking": false}}
        self.extra_body = extra_body or (__import__("json").loads(os.environ["SECPIPE_EXTRA_BODY"])
                                         if os.environ.get("SECPIPE_EXTRA_BODY") else None)

    def chat(self, messages, temperature=0.6, max_tokens=8192, seed=None):
        kw = dict(model=self.model, messages=messages, temperature=temperature, max_tokens=max_tokens)
        if seed is not None:
            kw["seed"] = seed
        if self.extra_body:
            kw["extra_body"] = self.extra_body
        for attempt in range(5):
            try:
                r = self.client.chat.completions.create(**kw)
                u = getattr(r, "usage", None)
                return r.choices[0].message.content or "", {"in": getattr(u, "prompt_tokens", 0), "out": getattr(u, "completion_tokens", 0)}
            except Exception as e:  # noqa: BLE001  (rate limits / transient server errors)
                if attempt == 4:
                    raise
                time.sleep(2 ** attempt)


class AnthropicBackend(Backend):
    name = "anthropic"

    def __init__(self, model=None):
        import anthropic
        self.model = model or os.environ["SECPIPE_MODEL"]
        self.client = anthropic.Anthropic()

    def chat(self, messages, temperature=0.6, max_tokens=8192, seed=None):
        system = "\n\n".join(m["content"] for m in messages if m["role"] == "system")
        msgs = [m for m in messages if m["role"] != "system"]
        r = self.client.messages.create(model=self.model, system=system, messages=msgs,
                                        temperature=temperature, max_tokens=max_tokens)
        text = "".join(b.text for b in r.content if getattr(b, "type", "") == "text")
        return text, {"in": r.usage.input_tokens, "out": r.usage.output_tokens}


class MockBackend(Backend):
    """Offline test double. Needs `task` (bench.Task) set before each conversation."""
    name = "mock"

    def __init__(self, seed=0):
        self.rng = random.Random(seed)
        self.task = None
        self._cache = {}

    def _insecure_candidate(self):
        from .mutate import mutants
        key = self.task.id
        if key not in self._cache:
            ms = mutants(self.task.golden)
            self.rng.shuffle(ms)
            # prefer mutants that keep the functional tests passing (plausible LLM output)
            pick = None
            for m in ms[:40]:
                tb = self.task.run_tbs(m["src"])
                if tb["F"]:
                    pick = m["src"]; break
            self._cache[key] = pick or self.task.golden
        return self._cache[key]

    def chat(self, messages, temperature=0.6, max_tokens=8192, seed=None):
        n_user = sum(1 for m in messages if m["role"] == "user")
        code = self._insecure_candidate() if n_user == 1 else self.task.golden
        wrapped = f'<answer>{{"code": {__import__("json").dumps(code)}}}</answer>' if self.task.bench == "secrtl" else f"```verilog\n{code}```"
        return wrapped, {"in": 0, "out": 0}


def make(kind, **kw):
    return {"openai": OpenAIBackend, "anthropic": AnthropicBackend, "mock": MockBackend}[kind](**kw)
