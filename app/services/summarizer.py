class Summarizer:
    def summarize(self, normalized: dict) -> tuple[str, str]:
        raise NotImplementedError


class RuleBasedSummarizer(Summarizer):
    def summarize(self, normalized: dict) -> tuple[str, str]:
        obj = normalized.get("object_name", "objeto")
        event_type = normalized.get("event_type", "atualização")
        value = normalized.get("key_fact", "dados atualizados")
        pt = f"{obj}: {event_type} com destaque para {value}."
        en = f"{obj}: {event_type} update highlighting {value}."
        return pt, en
