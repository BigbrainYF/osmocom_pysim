# -*- coding: utf-8 -*-

""" pySim: Logging
"""

#
# (C) 2025 by Sysmocom s.f.m.c. GmbH
# All Rights Reserved
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 2 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <http://www.gnu.org/licenses/>.
#

import logging
from cmd2 import style

class PySimLogHandler(logging.Handler):
    def __init__(self, log_callback):
        super().__init__()
        self.log_callback = log_callback

    def emit(self, record):
        formatted_message = self.format(record)
        self.log_callback(formatted_message, record)

class PySimLogger:
    """
    Static class to centralize the log output of PySim applications. This class can be used to print log messages from
    any pySim module. Configuration of the log behaviour (see setup method) is entirely optional. If no setup is made,
    safe defaults will apply and the logging will behave like a normal print statement.
    """

    print_callback = None
    formatter = logging.Formatter("%(levelname)s %(name)s: %(message)s")
    colors = {}

    def __init__(self):
        raise RuntimeError('static class, do not instantiate')

    @staticmethod
    def setup(print_callback, colors:dict = {}):
        """
        Setup the logger. This is an optional function call. In case this method is not called, default settings apply.
        Args:
            print_callback : A callback function that accepts the resulting log string as input
            colors : An optional dict through which certain log levels can be assigned a color.
                     (e.g. {logging.WARN: YELLOW})
        """
        PySimLogger.print_callback = print_callback
        PySimLogger.colors = colors

    @staticmethod
    def _log_callback(message, record):
        if not PySimLogger.print_callback:
            # In case no print callback has been set display the message as if it were printed trough a normal
            # python print statement.
            print(record.message)
        else:
            # When a print callback is set, use it to display the log line. Apply color if the API user chose one
            formatted_message = logging.Formatter.format(PySimLogger.formatter, record)
            color = PySimLogger.colors.get(record.levelno)
            if color:
                PySimLogger.print_callback(style(formatted_message, fg = color))
            else:
                PySimLogger.print_callback(formatted_message)

    @staticmethod
    def get(module_name: str):
        """
        Set up and return a new python logger object
        Args:
            module_name : Name of the module (or class)
        """
        logger = logging.getLogger(module_name)
        logger.setLevel(logging.DEBUG)
        handler = PySimLogHandler(log_callback=PySimLogger._log_callback)
        logger.addHandler(handler)
        return logger

