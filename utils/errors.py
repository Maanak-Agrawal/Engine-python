
class AssetError(Exception):
    def __init__(self, *args):
        super().__init__(*args)

class ConfigError(Exception):
    def __init__(self, *args):
        super().__init__(*args)