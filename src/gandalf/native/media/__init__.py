"""media: pictures, videos and voice notes, made by OpenAI's models with the key in OPENAI_API_KEY. Making one
spends the user's money, so each asks first; what is made goes into the workspace and shows in the chat. Hearing a
voice note (transcribing it) reads only. Each model can be changed by its GANDALF_*_MODEL setting."""

import asyncio
import os

from openai import OpenAI

MODELS = {
    "image": os.environ.get("GANDALF_IMAGE_MODEL", "gpt-image-2.6-flare"),
    "video": os.environ.get("GANDALF_VIDEO_MODEL", "sora-2"),
    "voice": os.environ.get("GANDALF_VOICE_MODEL", "gpt-4o-mini-tts"),
    "hearing": os.environ.get("GANDALF_HEARING_MODEL", "gpt-4o-transcribe"),
}
CLIENT = None  # tests put a stand-in here


def client():
    if CLIENT:
        return CLIENT
    if not os.environ.get("OPENAI_API_KEY"):
        raise ValueError("making media needs an OpenAI key: set OPENAI_API_KEY where Gandalf runs")
    return OpenAI()


async def off(work, *args, **kwargs):
    """The SDK's calls block, so they run beside the chat, not in its way."""
    return await asyncio.to_thread(work, *args, **kwargs)
