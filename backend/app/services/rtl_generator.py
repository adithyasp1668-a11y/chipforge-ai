from .agnes_service import agnes


def generate(item):
    return agnes(item.name, item.request)
