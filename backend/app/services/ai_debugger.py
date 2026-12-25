from .agnes_service import agnes


def repair(item):
    if not item.failure:
        raise ValueError("Run verification first")
    return agnes(**item.model_dump(exclude={"previous"}))
