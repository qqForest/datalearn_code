def normalize_output(text: str) -> str:
    if text is None:
        return ""
    s = str(text).replace("\r\n", "\n").replace("\r", "\n")
    return s.strip()


def output_matches(expected: str, actual: str) -> bool:
    return normalize_output(expected) == normalize_output(actual)


def award_achievement_if_eligible(user, condition_type: str):
    from apps.progress.models import Achievement, UserAchievement

    achievement = Achievement.objects.filter(condition__type=condition_type).first()
    if achievement:
        UserAchievement.objects.get_or_create(user=user, achievement=achievement)
