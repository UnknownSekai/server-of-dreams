from helpers.config import config


def response_headers() -> dict:
    return {"X-FM": str(config["feature_maintenance_flags"])}
