import logging
import os.path
import yaml

DEFAULT_CONFIG_DIR = os.path.join(os.path.expanduser("~"), ".dooblr", "measurements")
DEFAULT_MAIN_CONFIG = {
    "global": {
        "config-dir": DEFAULT_CONFIG_DIR,
    },
    "mqtt": {
        "host": "localhost",
        "port": 1883,
    },
    "influxdb": {
        "host": "localhost",
        "port": 8086,
        "username": "root",
        "password": "root",
        "database": "dooblr",
    },
}


class DooblrConfigError(Exception):
    def __init__(self, *args, **kwargs):
        """TODO: Implement this function"""
        super(DooblrConfigError, self).__init__(*args, **kwargs)


class MainConfig(object):

    def __init__(self):
        """TODO: Implement this function"""
        self._logger = logging.getLogger(__name__)
        self.config = DEFAULT_MAIN_CONFIG.copy()

    def load(self, filepath):
        """TODO: Implement this function"""
        try:
            with open(filepath, 'r') as f:
                config_text = f.read()
            self._parse(config_text)
        except IOError as e:
            raise DooblrConfigError("Could not read config file {}: {}".format(filepath, str(e)))

    def _parse(self, config_text):
        """TODO: Implement this function"""
        try:
            user_config = yaml.safe_load(config_text)
        except yaml.YAMLError as e:
            raise DooblrConfigError("Could not parse YAML config: {}".format(str(e)))
        
        if user_config is None:
            self._logger.warning("Config file was empty, using defaults.")
            return
            
        self.config = self._dict_merge(user_config, DEFAULT_MAIN_CONFIG)

    def _dict_merge(self, user, default):
        """TODO: Implement this function"""
        result = default.copy()
        
        for key, value in user.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._dict_merge(value, result[key])
            else:
                result[key] = value
                
        return result

    @staticmethod
    def save_default_config(path):
        """TODO: Implement this function"""
        try:
            # Create directory if it doesn't exist
            directory = os.path.dirname(path)
            if directory and not os.path.exists(directory):
                os.makedirs(directory)
                
            with open(path, 'w') as f:
                yaml.dump(DEFAULT_MAIN_CONFIG, f, default_flow_style=False, indent=2)
        except IOError as e:
            raise DooblrConfigError("Could not write default config to {}: {}".format(path, str(e)))


class MeasurementConfig(object):
    def __init__(self):
        """TODO: Implement this function"""
        self._logger = logging.getLogger(__name__)
        self._config = None
        self.measurements = {}

    def load(self, filepath):
        with open(filepath, 'r') as config_file:
            self._parse(config_file.read())

    def _parse(self, config_text):
        self._config = yaml.safe_load(config_text)
        if self._config is None:
            self._logger.warning("Measurement config was empty.")
            return

        for measurement in self._config:
            self.measurements[measurement] = {}

            if "fields" not in self._config[measurement]:
                raise DooblrConfigError("Measurement {m} does not contain required property 'fields'".format(
                    m=measurement))
            else:
                self.measurements[measurement]["fields"] = self._listify(self._config[measurement]["fields"])

            if "topics" not in self._config[measurement]:
                raise DooblrConfigError("Measurement {m} does not contain required property 'topics'".format(
                    m=measurement))
            else:
                self.measurements[measurement]["topics"] = self._listify(self._config[measurement]["topics"])

            if "tags" not in self._config[measurement]:
                self._logger.info("Measurement {m} does not contain optional property 'tags'".format(m=measurement))
                self.measurements[measurement]["tags"] = []
            else:
                self.measurements[measurement]["tags"] = self._listify(self._config[measurement]["tags"])

            if "optional_tags" not in self._config[measurement]:
                self._logger.info("Measurement {m} does not contain optional property 'optional_tags'".format(
                    m=measurement))
                self.measurements[measurement]["optional_tags"] = []
            else:
                self.measurements[measurement]["optional_tags"] = self._listify(
                    self._config[measurement]["optional_tags"])

    @staticmethod
    def _listify(items):
        item_list = items
        if not isinstance(item_list, list):
            item_list = [items]
        return item_list

    @staticmethod
    def save_default_config(path):
        sample_config = {
            "my_measurement": {
                "fields": ["important_value"],
                "topics": ["dooblr/testing/device"],
                "tags": ["tag1", "tag2"],
                "optional_tags": ["option"]
            }}
        with open(path, 'w') as f:
            yaml.dump(sample_config, f, default_flow_style=False)
