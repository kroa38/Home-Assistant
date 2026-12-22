@service
def test_requirements():
    """pyscript.test_requirements"""
    import bs4
    import requests
    import yaml

    log.error(f"bs4 version: {bs4.__version__}")
    log.error(f"requests version: {requests.__version__}")
    log.error(f"pyyaml version: {yaml.__version__}")
