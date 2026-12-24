from .models import ProductionIR


def _timestamp(ms: int) -> str:
    seconds, millis = divmod(ms, 1000)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02}:{minutes:02}:{seconds:02},{millis:03}"


def render_srt(ir: ProductionIR) -> str:
    cues = []
    for shot in ir.shots:
        text = "\n".join(line.strip() for line in shot.voiceover.splitlines() if line.strip())
        if text:
            timing = f"{_timestamp(shot.start_ms)} --> {_timestamp(shot.end_ms)}"
            cues.append(f"{len(cues) + 1}\n{timing}\n{text}\n")
    return "\n".join(cues)
