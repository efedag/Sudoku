def format_time(seconds: float) -> str:
    total = int(seconds)
    m = total // 60
    s = total % 60
    return f"{m:02d}:{s:02d}"
