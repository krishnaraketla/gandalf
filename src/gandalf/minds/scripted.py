class ScriptedMind:
    """Answers from a prepared list, in order, each checked against the shape asked for. For tests and offline demos."""

    def __init__(self, *replies: str):
        self.replies, self.asked, self.systems = list(replies), [], []

    async def ask(self, system: str, prompt: str, shape):
        self.asked.append(prompt)
        self.systems.append(system)
        return shape.model_validate_json(self.replies.pop(0))
