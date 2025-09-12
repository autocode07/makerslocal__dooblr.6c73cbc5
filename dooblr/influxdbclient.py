import logging
import influxdb
from influxdb.exceptions import InfluxDBClientError
from schema import Schema, And, Or, Optional, SchemaError
import six


class DooblrInfluxDBError(Exception):
    def __init__(self, *args, **kwargs):
        Exception.__init__(self, *args, **kwargs)


class InfluxDBClient(object):
    def __init__(self, host='localhost', port=8086, username='root', password=
        'root', database='dooblr'):
        """TODO: Implement this function"""
        pass

    def write(self, data_dict):
        try:
            self._validate_data(data_dict)
        except SchemaError as e:
            self._logger.error("Data in InfluxDB write() is not valid: {e}".format(e=e))
        self._client.write_points([data_dict])

    @staticmethod
    def _validate_data(data_dict):
        schema = Schema({
            "measurement": And(Or(*six.string_types), len),
            "fields": And(dict, len),
            Optional("tags"): And(dict)
        })

        try:
            schema.validate(data_dict)
        except SchemaError as e:
            raise DooblrInfluxDBError(e)
