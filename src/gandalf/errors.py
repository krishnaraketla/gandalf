class RuneFailed(Exception):
    """A rune could not do what its card promises. Always loud, never a wrong answer."""


class SiteRefused(RuneFailed):
    """The site turned our browser away: a bot challenge, a block, or a rate limit."""


class MindFailed(Exception):
    """A model call returned nothing usable."""


class ThreadDown(Exception):
    """A mithril thread to an outside app could not be opened."""
